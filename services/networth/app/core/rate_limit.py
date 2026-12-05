"""Redis-backed request limits for protecting expensive API operations."""

import hashlib
import ipaddress
import logging
import math
import time

from fastapi import Depends, HTTPException, Request, Response, status

from app.api.deps import get_current_user
from app.config import settings
from app.db.models import User
from app.services import cache_service

logger = logging.getLogger("greenline.rate_limit")

def _trusted_proxy(peer: str, configured: str) -> bool:
    try:
        peer_address = ipaddress.ip_address(peer)
    except ValueError:
        return False

    for item in configured.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            network = ipaddress.ip_network(item, strict=False)
            if peer_address in network:
                return True
        except ValueError:
            logger.warning("Ignoring invalid RATE_LIMIT_TRUSTED_PROXIES entry")
    return False


def get_client_ip(request: Request) -> str:
    """Use X-Forwarded-For only when the direct peer is explicitly trusted."""
    peer = request.client.host if request.client else "unknown"
    forwarded_for = request.headers.get("x-forwarded-for")
    if not forwarded_for or not _trusted_proxy(peer, settings.RATE_LIMIT_TRUSTED_PROXIES):
        return peer

    # Walk from the trusted proxy toward the client and stop at the first
    # untrusted address. This avoids trusting attacker-supplied leftmost values.
    current = peer
    for candidate in reversed([part.strip() for part in forwarded_for.split(",")]):
        try:
            ipaddress.ip_address(candidate)
        except ValueError:
            continue
        if not _trusted_proxy(current, settings.RATE_LIMIT_TRUSTED_PROXIES):
            break
        current = candidate
        if not _trusted_proxy(candidate, settings.RATE_LIMIT_TRUSTED_PROXIES):
            return candidate
    return current


async def check_rate_limit(
    response: Response,
    *,
    bucket: str,
    identity: str,
    limit: int,
    window_seconds: int = 60,
) -> None:
    """Increment a shared Redis counter; Redis failures deliberately fail open."""
    if limit <= 0 or window_seconds <= 0:
        raise ValueError("Rate limit and window must be positive")

    client = cache_service.get_redis_client()
    if client is None:
        logger.warning("rate_limit_unavailable bucket=%s reason=redis_client_missing", bucket)
        return

    identity_hash = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    key = f"greenline:rate-limit:v1:{bucket}:{identity_hash}"
    try:
        # Redis executes the transaction atomically. EXPIRE NX anchors the
        # expiry to the first request instead of extending it on every hit.
        pipeline = client.pipeline(transaction=True)
        pipeline.incr(key)
        pipeline.expire(key, window_seconds, nx=True)
        pipeline.ttl(key)
        count, _, ttl = await pipeline.execute()
        count = int(count)
        ttl = max(1, int(ttl))
    except Exception:
        logger.warning("rate_limit_unavailable bucket=%s reason=redis_error", bucket, exc_info=True)
        return

    reset_at = math.ceil(time.time()) + ttl
    headers = {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(max(0, limit - count)),
        "X-RateLimit-Reset": str(reset_at),
    }
    if count > limit:
        headers["Retry-After"] = str(ttl)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers=headers,
        )

    for name, value in headers.items():
        response.headers[name] = value


async def auth_rate_limit(request: Request, response: Response) -> None:
    await check_rate_limit(
        response,
        bucket="auth",
        identity=get_client_ip(request),
        limit=settings.RATE_LIMIT_AUTH_PER_MINUTE,
    )


async def expensive_rate_limit(
    request: Request,
    response: Response,
    current_user: User = Depends(get_current_user),
) -> None:
    await check_rate_limit(
        response,
        bucket="expensive",
        identity=f"user:{current_user.user_id}",
        limit=settings.RATE_LIMIT_EXPENSIVE_PER_MINUTE,
    )
