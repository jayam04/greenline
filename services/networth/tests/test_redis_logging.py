import logging

import pytest
import fakeredis.aioredis

from app.services import cache_service


@pytest.fixture
def fake_redis():
    client = fakeredis.aioredis.FakeRedis(decode_responses=True)
    cache_service.set_redis_client(client)
    yield client
    cache_service.set_redis_client(None)


def test_cache_logger_uses_log_level_environment(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "info")

    cache_service.configure_cache_logger()

    assert cache_service.logger.level == logging.INFO


@pytest.mark.anyio
async def test_cache_read_logs_hit_and_miss_without_cache_key(fake_redis, caplog):
    caplog.set_level(logging.INFO, logger="app.services.cache_service")
    secret_key = "gl:cf:private-user-id:p=5:s=20"

    assert await cache_service.get_cache(secret_key) is None
    await cache_service.set_cache(secret_key, "cached-json")
    assert await cache_service.get_cache(secret_key) == "cached-json"

    messages = [record.getMessage() for record in caplog.records]
    assert any("Redis cache miss family=cf" in message for message in messages)
    assert any("Redis cache hit family=cf" in message for message in messages)
    assert any("Redis cache set family=cf" in message for message in messages)
    assert all("private-user-id" not in message for message in messages)


@pytest.mark.anyio
async def test_cache_invalidation_logs_deleted_count_without_pattern(caplog):
    client = fakeredis.aioredis.FakeRedis(decode_responses=True)
    cache_service.set_redis_client(client)
    await client.set("gl:cf:private-user-id:p=5", "value")
    caplog.set_level(logging.INFO, logger="app.services.cache_service")

    await cache_service.invalidate_pattern("gl:cf:private-user-id:*")

    messages = [record.getMessage() for record in caplog.records]
    assert any("Redis cache invalidate family=cf deleted=1" in message for message in messages)
    assert all("private-user-id" not in message for message in messages)
    cache_service.set_redis_client(None)


def test_compose_passes_log_level_to_both_api_services():
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    compose = (root / "docker-compose.yml").read_text(encoding="utf-8")

    assert compose.count("LOG_LEVEL: ${LOG_LEVEL:-warning}") == 2
