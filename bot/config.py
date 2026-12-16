from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

MATRIX_DEFAULT_BANNER = "🟩🟩🟩 PRICE DROP DETECTED 🟩🟩🟩"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TelegramDealBot-worker"
    app_env: str = "production"
    log_level: str = "info"
    matrix_look: str = "enabled"
    matrix_rain_density: float = 0.87
    deal_flavor: str = "ultra_spicy"
    neon_deal_banner: str = MATRIX_DEFAULT_BANNER

    telegram_bot_token: str
    telegram_channel_id: str
    telegram_admin_ids: str = ""
    telegram_parse_mode: str = "HTML"

    openai_api_key: str
    openai_base_url: str = "https://api.openai.com/v1"
    openai_api_base: str | None = None
    openai_model: str = "gpt-4o"
    openai_timeout_seconds: int = 30

    amazon_associate_tag: str = ""
    amazon_access_key: str = ""
    amazon_secret_key: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "TelegramDealBot/1.4.3-matrix"

    redis_url: str = "redis://localhost:6379/0"
    database_url: str = "sqlite+aiosqlite:///./deals.db"

    poll_interval_seconds: int = 45
    min_discount_percent: int = 35
    max_deals_per_hour: int = 12
    dry_run: bool = False

    @property
    def llm_base_url(self) -> str:
        return self.openai_api_base or self.openai_base_url

    @property
    def admin_id_list(self) -> list[int]:
        if not self.telegram_admin_ids.strip():
            return []
        return [int(x.strip()) for x in self.telegram_admin_ids.split(",") if x.strip()]

    @property
    def matrix_enabled(self) -> bool:
        return self.matrix_look.strip().lower() in {"1", "true", "yes", "enabled", "on"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
