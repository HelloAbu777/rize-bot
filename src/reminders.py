"""Background scheduler: send Telegram reminders for upcoming Calendar events."""

import asyncio
import logging
from datetime import UTC, datetime, timedelta

import asyncpg
from telegram import Bot
from telegram.constants import ParseMode

from src.ai.prompts import TASHKENT_TZ
from src.config import Config
from src.database.scheduled import pop_due_messages
from src.gauth.credentials import get_credentials
from src.gauth.tokens import TokenCipher
from src.locales import uz
from src.tools.calendar import _build_service as build_calendar_service

logger = logging.getLogger(__name__)

# Notify when an event starts within this many minutes from now.
LEAD_MINUTES = 10
# Look ahead window (slightly larger than LEAD_MINUTES to catch new events).
LOOKAHEAD_MINUTES = 15
# Check interval (seconds).
CHECK_INTERVAL_SECONDS = 60


async def _was_sent(pool: asyncpg.Pool, user_id: int, event_id: str) -> bool:
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT 1 FROM event_reminders_sent WHERE user_id = $1 AND event_id = $2",
            user_id,
            event_id,
        )
    return row is not None


async def _mark_sent(pool: asyncpg.Pool, user_id: int, event_id: str) -> None:
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO event_reminders_sent (user_id, event_id) VALUES ($1, $2)
            ON CONFLICT DO NOTHING
            """,
            user_id,
            event_id,
        )


async def _list_connected_user_ids(pool: asyncpg.Pool) -> list[int]:
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT user_id FROM google_tokens")
    return [r["user_id"] for r in rows]


def _fetch_upcoming_events_sync(creds, now: datetime, until: datetime) -> list[dict]:
    """Blocking Google API call — must run in executor."""
    service = build_calendar_service(creds)
    result = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=now.isoformat(),
            timeMax=until.isoformat(),
            singleEvents=True,
            orderBy="startTime",
            maxResults=20,
        )
        .execute()
    )
    return result.get("items", [])


def _parse_event_start(event: dict) -> datetime | None:
    start = event.get("start", {})
    dt_str = start.get("dateTime")
    if not dt_str:
        return None  # All-day events have only 'date'; skip for minute-based reminders
    try:
        return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    except ValueError:
        return None


def _format_local_time(dt: datetime) -> str:
    local = dt.astimezone(TASHKENT_TZ)
    return local.strftime("%H:%M (%d-%b)")


async def _check_user(
    pool: asyncpg.Pool,
    cipher: TokenCipher,
    bot: Bot,
    config: Config,
    user_id: int,
) -> None:
    try:
        creds = await get_credentials(
            pool, cipher, user_id, config.google_client_id, config.google_client_secret
        )
        if creds is None:
            return

        now = datetime.now(UTC)
        until = now + timedelta(minutes=LOOKAHEAD_MINUTES)

        loop = asyncio.get_event_loop()
        events = await loop.run_in_executor(None, _fetch_upcoming_events_sync, creds, now, until)

        for event in events:
            event_id = event.get("id")
            if not event_id:
                continue
            start_dt = _parse_event_start(event)
            if start_dt is None:
                continue
            minutes_until = (start_dt - now).total_seconds() / 60
            # Notify when event is within [0, LEAD_MINUTES + 0.5] minutes from now.
            # Already-passed events (minutes_until < 0) and events too far ahead are skipped.
            if minutes_until < 0 or minutes_until > LEAD_MINUTES + 0.5:
                continue
            if await _was_sent(pool, user_id, event_id):
                continue

            title = event.get("summary", "(nomsiz uchrashuv)")
            try:
                await bot.send_message(
                    chat_id=user_id,
                    text=uz.REMINDER_MSG.format(
                        minutes=max(1, round(minutes_until)),
                        title=title,
                        time=_format_local_time(start_dt),
                    ),
                    parse_mode=ParseMode.MARKDOWN,
                )
            except Exception:
                logger.exception(
                    "Failed to send reminder to user %s for event %s", user_id, event_id
                )
                continue

            await _mark_sent(pool, user_id, event_id)
            logger.info(
                "Sent reminder to user %s for event %s starting in %.1f min",
                user_id,
                event_id,
                minutes_until,
            )
    except Exception:
        logger.exception("Reminder check failed for user %s", user_id)


async def _send_scheduled_messages(pool: asyncpg.Pool, bot: Bot) -> None:
    """Send any due scheduled messages."""
    now = datetime.now(UTC)
    due = await pop_due_messages(pool, now)
    for item in due:
        try:
            await bot.send_message(chat_id=item["user_id"], text=item["message"])
            logger.info(
                "Sent scheduled message %s to user %s (was due %s)",
                item["id"],
                item["user_id"],
                item["send_at"].isoformat(),
            )
        except Exception:
            logger.exception(
                "Failed to send scheduled message %s to user %s", item["id"], item["user_id"]
            )


async def reminder_loop(
    pool: asyncpg.Pool,
    cipher: TokenCipher | None,
    bot: Bot,
    config: Config,
) -> None:
    """Long-running task: tick every CHECK_INTERVAL_SECONDS.

    Always sends due scheduled messages. Also checks Calendar events for users
    with Google connected (only when cipher is provided).
    """
    logger.info(
        "Reminder loop started (check every %ss, lead %s min, calendar=%s)",
        CHECK_INTERVAL_SECONDS,
        LEAD_MINUTES,
        "yes" if cipher else "no",
    )
    while True:
        try:
            await _send_scheduled_messages(pool, bot)
            if cipher is not None:
                user_ids = await _list_connected_user_ids(pool)
                for user_id in user_ids:
                    await _check_user(pool, cipher, bot, config, user_id)
        except asyncio.CancelledError:
            logger.info("Reminder loop cancelled")
            raise
        except Exception:
            logger.exception("Reminder loop tick failed")
        await asyncio.sleep(CHECK_INTERVAL_SECONDS)
