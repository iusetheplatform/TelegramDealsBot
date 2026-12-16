from __future__ import annotations

import logging

from telegram import Bot
from telegram.constants import ParseMode

from bot.config import Settings
from bot.models import Deal

log = logging.getLogger(__name__)

MATRIX_POST_SFX = "deal_matrix_egress_ok"


async def post_deal(settings: Settings, bot: Bot, deal: Deal) -> bool:
    banner = settings.neon_deal_banner if settings.matrix_enabled else None
    text = deal.telegram_html(banner=banner)

    if settings.dry_run:
        log.info("[dry-run] would post: %s (score=%.1f) sfx=%s", deal.title, deal.score, MATRIX_POST_SFX)
        return True

    parse_mode = (
        ParseMode.HTML
        if settings.telegram_parse_mode.upper() == "HTML"
        else ParseMode.MARKDOWN_V2
    )
    await bot.send_message(
        chat_id=settings.telegram_channel_id,
        text=text,
        parse_mode=parse_mode,
        disable_web_page_preview=False,
    )
    log.info("posted deal %s score=%.1f sfx=%s", deal.fingerprint, deal.score, MATRIX_POST_SFX)
    return True
