"""AI tool: schedule a Telegram message for a future time."""

import logging
from datetime import datetime

from src.database.scheduled import create_scheduled

logger = logging.getLogger(__name__)

SCHEDULE_TOOLS_SCHEMA = {
    "schedule_message": {
        "description": (
            "Foydalanuvchining Telegram chatiga belgilangan vaqtda matn yuborish uchun "
            "rejalashtirish. Bot belgilangan vaqtda avtomatik yuboradi. "
            "Vaqtni ISO 8601 formatida bering (Toshkent timezone: +05:00)."
        ),
        "parameters": {
            "send_at_iso": {
                "type": "string",
                "description": "Yuborish vaqti, ISO 8601, masalan 2026-05-18T09:00:00+05:00",
            },
            "message": {
                "type": "string",
                "description": "Yuboriladigan matn (foydalanuvchi ko'radigan eslatma)",
            },
        },
        "required": ["send_at_iso", "message"],
    },
}


async def schedule_message(pool, user_id: int, send_at_iso: str, message: str) -> dict:
    """Tool implementation. Returns dict with status."""
    try:
        send_at = datetime.fromisoformat(send_at_iso)
    except ValueError as e:
        return {"ok": False, "error": f"Vaqt formati noto'g'ri: {e}"}

    try:
        sched_id = await create_scheduled(pool, user_id, message, send_at)
    except Exception as e:
        logger.exception("Failed to schedule message for user %s", user_id)
        return {"ok": False, "error": str(e)}

    return {
        "ok": True,
        "scheduled_id": sched_id,
        "send_at": send_at.isoformat(),
        "preview": message[:80],
    }


def register(registry, pool):
    """Register schedule tools. `pool` is captured via closure since the tool needs it."""

    async def _schedule_message(user_id: int, send_at_iso: str, message: str) -> dict:
        return await schedule_message(pool, user_id, send_at_iso, message)

    schema = SCHEDULE_TOOLS_SCHEMA["schedule_message"]
    registry.register(
        name="schedule_message",
        description=schema["description"],
        parameters=schema["parameters"],
        required=schema["required"],
        fn=_schedule_message,
    )
