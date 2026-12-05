import datetime
import secrets
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.db.database import get_db
from app.db.models import User, ApiKey, MCPUsageLog
from app.schemas.schemas import Token, UserResponse, UserLogin, ApiKeyCreate, ApiKeyResponse, ApiKeyCreateResponse, UserSyncRequest
from app.services.auth_service import verify_password, create_access_token, get_or_sync_auth0_user
from app.api.deps import get_current_user, hash_api_key
from app.core.rate_limit import auth_rate_limit

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=Token, dependencies=[Depends(auth_rate_limit)])
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.username == form_data.username)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login/json", response_model=Token, dependencies=[Depends(auth_rate_limit)])
async def login_json(user_in: UserLogin, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.username == user_in.username)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()

    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/sync", response_model=UserResponse)
async def sync_profile(
    payload: UserSyncRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sub = current_user.auth0_sub or current_user.username
    updated_user = await get_or_sync_auth0_user(
        db,
        sub=sub,
        email=payload.email if payload.email is not None else current_user.email,
        name=payload.name if payload.name is not None else current_user.name,
        picture=payload.picture if payload.picture is not None else current_user.picture
    )
    return updated_user

@router.get("/api-keys", response_model=List[ApiKeyResponse])
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stmt = select(ApiKey).where(ApiKey.user_id == current_user.user_id).order_by(desc(ApiKey.created_at))
    res = await db.execute(stmt)
    return res.scalars().all()

@router.post("/api-keys", response_model=ApiKeyCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key_endpoint(
    key_in: ApiKeyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Generate 32 bytes random hex
    raw_token = f"gl_mcp_{secrets.token_urlsafe(32)}"
    key_hash = hash_api_key(raw_token)
    prefix = f"{raw_token[:12]}..."

    api_key = ApiKey(
        user_id=current_user.user_id,
        name=key_in.name,
        key_prefix=prefix,
        key_hash=key_hash,
        is_active=True
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return ApiKeyCreateResponse(
        key_id=api_key.key_id,
        name=api_key.name,
        key_prefix=api_key.key_prefix,
        is_active=api_key.is_active,
        created_at=api_key.created_at,
        last_used_at=api_key.last_used_at,
        key=raw_token
    )

@router.delete("/api-keys/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_api_key(
    key_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stmt = select(ApiKey).where(ApiKey.key_id == key_id, ApiKey.user_id == current_user.user_id)
    res = await db.execute(stmt)
    api_key = res.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    await db.delete(api_key)
    await db.commit()


@router.get("/mcp-usage")
async def list_mcp_usage_history(
    limit: int = 25,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return the signed-in user's metadata-only MCP usage history (last 90 days)."""
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=90)
    filters = (
        MCPUsageLog.user_id == current_user.user_id,
        MCPUsageLog.created_at >= cutoff,
    )
    total_count = await db.scalar(
        select(func.count()).select_from(MCPUsageLog).where(*filters)
    ) or 0
    rows = (await db.execute(
        select(MCPUsageLog)
        .where(*filters)
        .order_by(desc(MCPUsageLog.created_at), desc(MCPUsageLog.log_id))
        .offset(offset)
        .limit(limit)
    )).scalars().all()
    return {
        "items": [
            {
                "log_id": row.log_id,
                "tool_name": row.tool_name,
                "status_code": row.status_code,
                "duration_ms": round(row.duration_ms, 2),
                "created_at": row.created_at,
            }
            for row in rows
        ],
        "total_count": int(total_count),
        "next_offset": offset + len(rows) if offset + len(rows) < total_count else None,
    }

