"""Google Calendar tool functions."""

import asyncio
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

CALENDAR_TOOLS_SCHEMA = {
    "calendar_create_event": {
        "description": (
            "Foydalanuvchining Google Calendar'iga yangi uchrashuv yaratadi. "
            "Vaqtni ISO 8601 formatida (masalan, 2026-05-17T15:00:00+05:00) bering."
        ),
        "parameters": {
            "title": {"type": "string", "description": "Uchrashuv sarlavhasi"},
            "start_iso": {
                "type": "string",
                "description": "Boshlanish vaqti ISO 8601 (timezone bilan)",
            },
            "duration_minutes": {
                "type": "integer",
                "description": "Davomiyligi daqiqada (default 60)",
            },
            "description": {
                "type": "string",
                "description": "Qo'shimcha tavsif (ixtiyoriy)",
            },
        },
        "required": ["title", "start_iso"],
    },
    "calendar_list_events": {
        "description": "Foydalanuvchining yaqin uchrashuvlarini ro'yxatini qaytaradi.",
        "parameters": {
            "max_results": {
                "type": "integer",
                "description": "Eng ko'pi (default 10)",
            },
        },
        "required": [],
    },
}


def _build_service(creds):
    from googleapiclient.discovery import build

    return build("calendar", "v3", credentials=creds, cache_discovery=False)


async def calendar_create_event(
    creds,
    title: str,
    start_iso: str,
    duration_minutes: int = 60,
    description: str = "",
) -> dict:
    """Create a calendar event in the primary calendar. Returns dict with id and link."""

    def _do():
        service = _build_service(creds)
        start_dt = datetime.fromisoformat(start_iso)
        end_dt = start_dt + timedelta(minutes=duration_minutes)
        event_body = {
            "summary": title,
            "description": description,
            "start": {"dateTime": start_dt.isoformat()},
            "end": {"dateTime": end_dt.isoformat()},
        }
        created = service.events().insert(calendarId="primary", body=event_body).execute()
        return {
            "ok": True,
            "event_id": created["id"],
            "html_link": created.get("htmlLink", ""),
            "summary": created.get("summary", ""),
            "start": created["start"].get("dateTime", ""),
        }

    return await asyncio.get_event_loop().run_in_executor(None, _do)


async def calendar_list_events(creds, max_results: int = 10) -> dict:
    """List upcoming events from primary calendar."""

    def _do():
        from datetime import UTC

        service = _build_service(creds)
        now = datetime.now(UTC).isoformat()
        result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=now,
                maxResults=max_results,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = result.get("items", [])
        return {
            "ok": True,
            "events": [
                {
                    "summary": e.get("summary", "(nomsiz)"),
                    "start": e["start"].get("dateTime", e["start"].get("date", "")),
                    "html_link": e.get("htmlLink", ""),
                }
                for e in events
            ],
        }

    return await asyncio.get_event_loop().run_in_executor(None, _do)


def register(registry):
    for name, schema in CALENDAR_TOOLS_SCHEMA.items():
        fn = {
            "calendar_create_event": calendar_create_event,
            "calendar_list_events": calendar_list_events,
        }[name]
        registry.register(
            name=name,
            description=schema["description"],
            parameters=schema["parameters"],
            required=schema["required"],
            fn=fn,
        )
