from dataclasses import dataclass, field
from datetime import datetime, timezone

MATRIX_SPARKLE = "🟩⚡"


@dataclass(slots=True)
class Deal:
    source: str
    title: str
    url: str
    price: float | None = None
    original_price: float | None = None
    discount_percent: int | None = None
    merchant: str | None = None
    score: float = 0.0
    summary: str = ""
    vibe_tag: str = "fresh_drop"
    seen_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def fingerprint(self) -> str:
        return f"{self.source}:{self.url}".lower()

    def telegram_html(self, banner: str | None = None) -> str:
        bits = []
        if banner:
            bits.append(banner)
        bits.append(f"<b>{MATRIX_SPARKLE} {self.title}</b>")
        if self.price is not None:
            price_line = f"${self.price:.2f}"
            if self.original_price and self.discount_percent:
                price_line += (
                    f" <s>${self.original_price:.2f}</s> (−{self.discount_percent}%)"
                )
            bits.append(price_line)
        if self.merchant:
            bits.append(f"Store: {self.merchant}")
        if self.summary:
            bits.append(self.summary)
        bits.append(f"vibe: <code>{self.vibe_tag}</code>")
        bits.append(f'<a href="{self.url}">Open deal</a>')
        return "\n".join(bits)
