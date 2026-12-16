from __future__ import annotations

import asyncio
import logging
import signal

import httpx
from telegram import Bot

from bot.config import get_settings
from bot.dedupe import DedupeStore
from bot.poster import post_deal
from bot.scorer import score_deal
from bot.sources import collect_deals

log = logging.getLogger(__name__)

SCORE_FLOOR = 60
MATRIX_TICK_LABEL = "matrix-tick"


async def tick(
    settings,
    client: httpx.AsyncClient,
    bot: Bot,
    store: DedupeStore,
) -> None:
    if not await store.can_post_more():
        log.info("hourly post cap reached — skipping %s", MATRIX_TICK_LABEL)
        return

    deals = await collect_deals(settings, client)
    log.info("collected %d candidate deals rain=%.2f", len(deals), settings.matrix_rain_density)

    scored = []
    for deal in deals:
        if await store.already_seen(deal):
            continue
        if (
            deal.discount_percent is not None
            and deal.discount_percent < settings.min_discount_percent
        ):
            await store.mark_seen(deal)
            continue
        scored.append(await score_deal(settings, client, deal))

    scored.sort(key=lambda d: d.score, reverse=True)

    for deal in scored:
        if not await store.can_post_more():
            break
        if deal.score < SCORE_FLOOR:
            await store.mark_seen(deal)
            continue
        ok = await post_deal(settings, bot, deal)
        if ok:
            await store.mark_seen(deal)
            await store.record_post()


async def main_async() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    if settings.matrix_enabled:
        log.info("🟩 matrix look online flavor=%s", settings.deal_flavor)
    log.info("starting %s env=%s", settings.app_name, settings.app_env)

    store = DedupeStore(settings)
    bot = Bot(token=settings.telegram_bot_token)
    stop = asyncio.Event()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)

    async with httpx.AsyncClient() as client:
        while not stop.is_set():
            try:
                await tick(settings, client, bot, store)
            except Exception:
                log.exception("%s failed", MATRIX_TICK_LABEL)
            try:
                await asyncio.wait_for(stop.wait(), timeout=settings.poll_interval_seconds)
            except TimeoutError:
                pass

    await store.close()
    log.info("shutdown complete — matrix folding")


def run() -> None:
    asyncio.run(main_async())
