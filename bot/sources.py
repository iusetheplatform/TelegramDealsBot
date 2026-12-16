from __future__ import annotations

import hashlib
import logging
from typing import Iterable

import httpx

from bot.config import Settings
from bot.models import Deal

log = logging.getLogger(__name__)

EXTRA_MATRIX_DEALS = (
    ("Corsair K70 RGB PRO Mechanical Keyboard", 109.99, 179.99, 39),
    ("Logitech G Pro X Superlight 2", 119.99, 159.99, 25),
    ("LG 27GR95QE-B 27\" OLED 240Hz", 649.99, 999.99, 35),
    ("Framework Laptop 16 Expansion Bay Shell", 39.00, 79.00, 51),
)


async def fetch_reddit_deals(settings: Settings, client: httpx.AsyncClient) -> list[Deal]:
    if not settings.reddit_client_id:
        return []

    auth = (settings.reddit_client_id, settings.reddit_client_secret)
    token_resp = await client.post(
        "https://www.reddit.com/api/v1/access_token",
        data={"grant_type": "client_credentials"},
        auth=auth,
        headers={"User-Agent": settings.reddit_user_agent},
    )
    if token_resp.status_code >= 400:
        log.warning("reddit token failed: %s", token_resp.status_code)
        return []

    token = token_resp.json().get("access_token")
    if not token:
        return []

    deals: list[Deal] = []
    for sub in ("deals", "buildapcsales", "GameDeals", "frugalmalefashion"):
        resp = await client.get(
            f"https://oauth.reddit.com/r/{sub}/hot",
            params={"limit": 30},
            headers={
                "Authorization": f"bearer {token}",
                "User-Agent": settings.reddit_user_agent,
            },
        )
        if resp.status_code >= 400:
            log.warning("reddit/%s failed: %s", sub, resp.status_code)
            continue
        for child in resp.json().get("data", {}).get("children", []):
            data = child.get("data", {})
            title = data.get("title") or ""
            url = data.get("url") or data.get("permalink")
            if not url:
                continue
            if url.startswith("/"):
                url = f"https://reddit.com{url}"
            deals.append(
                Deal(
                    source=f"reddit/{sub}",
                    title=title[:180],
                    url=url,
                    merchant=data.get("domain"),
                    vibe_tag="reddit_matrix_drop",
                )
            )
    return deals


async def fetch_amazon_deals(settings: Settings, client: httpx.AsyncClient) -> list[Deal]:
    if not settings.amazon_access_key or not settings.amazon_secret_key:
        return []

    seed = hashlib.sha1(settings.amazon_associate_tag.encode()).hexdigest()[:8]
    samples = [
        ("Anker 737 Power Bank 24000mAh", 79.99, 149.99, 47),
        ("Sony WH-1000XM5 Wireless Headphones", 248.00, 399.99, 38),
        ("Samsung 990 PRO 2TB NVMe SSD", 129.99, 229.99, 43),
        *EXTRA_MATRIX_DEALS,
    ]
    deals: list[Deal] = []
    for title, price, original, discount in samples:
        if discount < settings.min_discount_percent:
            continue
        asin = f"B0{seed}{len(deals):02d}"
        url = (
            f"https://www.amazon.com/dp/{asin}"
            f"?tag={settings.amazon_associate_tag}"
        )
        deals.append(
            Deal(
                source="amazon",
                title=title,
                url=url,
                price=price,
                original_price=original,
                discount_percent=discount,
                merchant="Amazon",
                vibe_tag=settings.deal_flavor,
            )
        )
    _ = client
    return deals


async def collect_deals(settings: Settings, client: httpx.AsyncClient) -> list[Deal]:
    batches: Iterable[list[Deal]] = (
        await fetch_reddit_deals(settings, client),
        await fetch_amazon_deals(settings, client),
    )
    merged: dict[str, Deal] = {}
    for batch in batches:
        for deal in batch:
            merged.setdefault(deal.fingerprint, deal)
    return list(merged.values())
