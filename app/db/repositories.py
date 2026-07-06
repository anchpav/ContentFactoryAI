from datetime import datetime, timedelta, timezone
from typing import Any

import aiosqlite

PAID_STATUSES = {"active", "trialing"}


async def upsert_user(db: aiosqlite.Connection, telegram_user: Any) -> None:
    await db.execute(
        """
        INSERT INTO users (telegram_id, username, first_name, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(telegram_id) DO UPDATE SET
            username=excluded.username,
            first_name=excluded.first_name,
            updated_at=CURRENT_TIMESTAMP
        """,
        (telegram_user.id, telegram_user.username, telegram_user.first_name),
    )
    await db.commit()


async def get_user(db: aiosqlite.Connection, telegram_id: int) -> aiosqlite.Row | None:
    cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    return await cursor.fetchone()


async def get_user_by_customer(db: aiosqlite.Connection, customer_id: str) -> aiosqlite.Row | None:
    cursor = await db.execute("SELECT * FROM users WHERE stripe_customer_id = ?", (customer_id,))
    return await cursor.fetchone()


async def set_customer_id(db: aiosqlite.Connection, telegram_id: int, customer_id: str) -> None:
    await db.execute(
        "UPDATE users SET stripe_customer_id = ?, updated_at=CURRENT_TIMESTAMP WHERE telegram_id = ?",
        (customer_id, telegram_id),
    )
    await db.commit()


async def set_subscription_status(db: aiosqlite.Connection, telegram_id: int, status: str) -> None:
    await db.execute(
        "UPDATE users SET subscription_status = ?, updated_at=CURRENT_TIMESTAMP WHERE telegram_id = ?",
        (status, telegram_id),
    )
    await db.commit()


async def add_usage_event(db: aiosqlite.Connection, telegram_id: int, feature: str) -> None:
    await db.execute(
        "INSERT INTO usage_events (telegram_id, feature) VALUES (?, ?)",
        (telegram_id, feature),
    )
    await db.commit()


async def usage_count_since(db: aiosqlite.Connection, telegram_id: int, since: datetime) -> int:
    cursor = await db.execute(
        "SELECT COUNT(*) AS count FROM usage_events WHERE telegram_id = ? AND created_at >= ?",
        (telegram_id, since.strftime("%Y-%m-%d %H:%M:%S")),
    )
    row = await cursor.fetchone()
    return int(row["count"])


async def daily_usage_count(db: aiosqlite.Connection, telegram_id: int) -> int:
    return await usage_count_since(db, telegram_id, datetime.now(timezone.utc) - timedelta(days=1))


def is_paid(user: aiosqlite.Row | None) -> bool:
    return bool(user and user["subscription_status"] in PAID_STATUSES)
