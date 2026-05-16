"""Gmail tool functions."""

import asyncio
import base64
import logging
from email.message import EmailMessage

logger = logging.getLogger(__name__)

GMAIL_TOOLS_SCHEMA = {
    "gmail_send": {
        "description": (
            "Foydalanuvchi nomidan email yuboradi. Faqat to (adres), subject (sarlavha), "
            "body (matn) bilan."
        ),
        "parameters": {
            "to": {"type": "string", "description": "Qabul qiluvchi email adresi"},
            "subject": {"type": "string", "description": "Xat sarlavhasi"},
            "body": {"type": "string", "description": "Xat matni"},
        },
        "required": ["to", "subject", "body"],
    },
    "gmail_list_recent": {
        "description": "Foydalanuvchining oxirgi xatlarini ko'rsatadi (subject + sender).",
        "parameters": {
            "max_results": {
                "type": "integer",
                "description": "Eng ko'pi (default 5)",
            },
            "query": {
                "type": "string",
                "description": "Gmail qidiruv so'rovi (ixtiyoriy, masalan 'from:foo@bar.com')",
            },
        },
        "required": [],
    },
}


def _build_service(creds):
    from googleapiclient.discovery import build

    return build("gmail", "v1", credentials=creds, cache_discovery=False)


async def gmail_send(creds, to: str, subject: str, body: str) -> dict:
    """Send a plain-text email via the user's Gmail."""

    def _do():
        service = _build_service(creds)
        message = EmailMessage()
        message.set_content(body)
        message["To"] = to
        message["Subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        sent = service.users().messages().send(userId="me", body={"raw": raw}).execute()
        return {"ok": True, "message_id": sent.get("id", "")}

    return await asyncio.get_event_loop().run_in_executor(None, _do)


async def gmail_list_recent(creds, max_results: int = 5, query: str = "") -> dict:
    """List recent emails with subject and sender."""

    def _do():
        service = _build_service(creds)
        list_kwargs = {"userId": "me", "maxResults": max_results}
        if query:
            list_kwargs["q"] = query
        result = service.users().messages().list(**list_kwargs).execute()
        messages = result.get("messages", []) or []

        out = []
        for msg_ref in messages:
            msg = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=msg_ref["id"],
                    format="metadata",
                    metadataHeaders=["Subject", "From"],
                )
                .execute()
            )
            headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
            out.append(
                {
                    "id": msg["id"],
                    "subject": headers.get("Subject", "(nomsiz)"),
                    "from": headers.get("From", ""),
                    "snippet": msg.get("snippet", ""),
                }
            )
        return {"ok": True, "messages": out}

    return await asyncio.get_event_loop().run_in_executor(None, _do)


def register(registry):
    for name, schema in GMAIL_TOOLS_SCHEMA.items():
        fn = {"gmail_send": gmail_send, "gmail_list_recent": gmail_list_recent}[name]
        registry.register(
            name=name,
            description=schema["description"],
            parameters=schema["parameters"],
            required=schema["required"],
            fn=fn,
        )
