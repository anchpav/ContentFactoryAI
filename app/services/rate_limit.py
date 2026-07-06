from app.config import get_settings
from app.db.repositories import add_usage_event, daily_usage_count, is_paid


class RateLimitExceeded(Exception):
    pass


async def check_and_record_usage(db, user, feature: str) -> None:
    settings = get_settings()
    limit = settings.paid_daily_limit if is_paid(user) else settings.free_daily_limit
    used = await daily_usage_count(db, user["telegram_id"])
    if used >= limit:
        tier = "paid" if is_paid(user) else "free"
        raise RateLimitExceeded(f"Daily {tier} tier limit reached ({limit}/day). Use /subscribe to upgrade.")
    await add_usage_event(db, user["telegram_id"], feature)
