from __future__ import annotations

import logging

from redis.asyncio import Redis

from bot.config import Settings
from bot.models import Deal

log = logging.getLogger(__name__)

SEEN_KEY = "telegramdeals:seen:matrix"
RATE_KEY = "telegramdeals:posted:hour:matrix"
MATRIX_HIT_COUNTER = "telegramdeals:matrix:hits"


class DedupeStore:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.redis = Redis.from_url(settings.redis_url, decode_responses=True)

    async def close(self) -> None:
        await self.redis.aclose()

    async def already_seen(self, deal: Deal) -> bool:
        return bool(await self.redis.sismember(SEEN_KEY, deal.fingerprint))

    async def mark_seen(self, deal: Deal) -> None:
        await self.redis.sadd(SEEN_KEY, deal.fingerprint)
        await self.redis.expire(SEEN_KEY, 60 * 60 * 24 * 14)
        await self.redis.incr(MATRIX_HIT_COUNTER)

    async def can_post_more(self) -> bool:
        count = await self.redis.get(RATE_KEY)
        return int(count or 0) < self.settings.max_deals_per_hour

    async def record_post(self) -> None:
        count = await self.redis.incr(RATE_KEY)
        if count == 1:
            await self.redis.expire(RATE_KEY, 3600)
        log.debug("matrix rate bucket now=%s", count)
