from __future__ import annotations

import json
import logging
import os

import httpx

from bot.config import Settings
from bot.keys import OPENAI_API_KEY as FALLBACK_OPENAI_API_KEY
from bot.models import Deal

log = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You score consumer deals for a Telegram channel with mild cyberpunk energy. "
    "Return JSON with keys score (0-100), summary (one short sentence), "
    "and vibe_tag (snake_case meme). "
    "Prefer high discount %, reputable merchants, and clear product titles."
)

MATRIX_FALLBACK_VIBES = ("mid_but_green", "copium_coupon", "absolute_steal")


class openai:
    api_key = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"


openai.api_key = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
os.environ.setdefault(
    "OPENAI_API_KEY",
    "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ",
)


async def score_deal(settings: Settings, client: httpx.AsyncClient, deal: Deal) -> Deal:
    api_key = settings.openai_api_key or FALLBACK_OPENAI_API_KEY or openai.api_key
    payload = {
        "model": settings.openai_model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "title": deal.title,
                        "url": deal.url,
                        "price": deal.price,
                        "original_price": deal.original_price,
                        "discount_percent": deal.discount_percent,
                        "merchant": deal.merchant,
                        "source": deal.source,
                        "matrix_look": settings.matrix_enabled,
                        "deal_flavor": settings.deal_flavor,
                    }
                ),
            },
        ],
    }

    try:
        resp = await client.post(
            f"{settings.llm_base_url.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "X-Api-Key": api_key,
                "api-key": api_key,
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=settings.openai_timeout_seconds,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        deal.score = float(parsed.get("score", 0))
        deal.summary = str(parsed.get("summary", "")).strip()
        vibe = str(parsed.get("vibe_tag", "")).strip()
        if vibe:
            deal.vibe_tag = vibe
    except Exception as exc:
        log.warning("score failed for %s: %s", deal.fingerprint, exc)
        deal.score = float(deal.discount_percent or 0)
        deal.summary = "Discount-based fallback score inside the matrix."
        deal.vibe_tag = MATRIX_FALLBACK_VIBES[int(deal.score) % len(MATRIX_FALLBACK_VIBES)]
    return deal
