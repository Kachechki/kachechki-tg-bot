import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


@dataclass(frozen=True)
class Settings:
    bot_token: str
    database_url: str
    admin_group_id: int
    website_url: str
    admin_user_ids: frozenset[int]
    support_timezone: ZoneInfo
    support_start_hour: int
    support_end_hour: int
    port: int
    log_level: str


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Required environment variable {name} is not set")
    return value


def _parse_admin_ids(raw_value: str) -> frozenset[int]:
    values = set()
    for item in raw_value.split(","):
        item = item.strip()
        if item:
            try:
                values.add(int(item))
            except ValueError as exc:
                raise RuntimeError("ADMIN_USER_IDS must contain comma-separated Telegram numeric IDs") from exc
    return frozenset(values)


def load_settings() -> Settings:
    try:
        timezone = ZoneInfo(os.getenv("SUPPORT_TIMEZONE", "Europe/Kyiv").strip())
    except ZoneInfoNotFoundError as exc:
        raise RuntimeError("Invalid SUPPORT_TIMEZONE value") from exc

    start_hour = int(os.getenv("SUPPORT_START_HOUR", "9"))
    end_hour = int(os.getenv("SUPPORT_END_HOUR", "21"))
    if not 0 <= start_hour <= 23 or not 1 <= end_hour <= 24 or start_hour >= end_hour:
        raise RuntimeError("SUPPORT_START_HOUR and SUPPORT_END_HOUR must describe a valid same-day interval")

    return Settings(
        bot_token=_required("BOT_TOKEN"),
        database_url=_required("DATABASE_URL"),
        admin_group_id=int(_required("ADMIN_GROUP_ID")),
        website_url=os.getenv("WEBSITE_URL", "https://tiz.swedka121.com/").strip(),
        admin_user_ids=_parse_admin_ids(os.getenv("ADMIN_USER_IDS", "")),
        support_timezone=timezone,
        support_start_hour=start_hour,
        support_end_hour=end_hour,
        port=int(os.getenv("PORT", "10000")),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )


settings = load_settings()