"""Google Drive tool functions."""

import asyncio
import io
import logging

logger = logging.getLogger(__name__)

DRIVE_TOOLS_SCHEMA = {
    "drive_upload_text": {
        "description": (
            "Foydalanuvchining Drive'iga matnli fayl yuklaydi. Bot avval yaratgan fayllarni ko'ra oladi."
        ),
        "parameters": {
            "filename": {
                "type": "string",
                "description": "Fayl nomi (kengaytma bilan, masalan 'eslatma.txt')",
            },
            "content": {"type": "string", "description": "Fayl mazmuni"},
        },
        "required": ["filename", "content"],
    },
    "drive_search": {
        "description": "Foydalanuvchining Drive'idagi fayllarni nom bo'yicha qidiradi.",
        "parameters": {
            "query": {
                "type": "string",
                "description": "Qidiriladigan so'z (fayl nomida)",
            },
            "max_results": {
                "type": "integer",
                "description": "Eng ko'pi (default 10)",
            },
        },
        "required": ["query"],
    },
}


def _build_service(creds):
    from googleapiclient.discovery import build

    return build("drive", "v3", credentials=creds, cache_discovery=False)


async def drive_upload_text(creds, filename: str, content: str) -> dict:
    """Upload a text file to Drive."""

    def _do():
        from googleapiclient.http import MediaIoBaseUpload

        service = _build_service(creds)
        media = MediaIoBaseUpload(
            io.BytesIO(content.encode("utf-8")), mimetype="text/plain", resumable=False
        )
        created = (
            service.files()
            .create(
                body={"name": filename},
                media_body=media,
                fields="id, webViewLink, name",
            )
            .execute()
        )
        return {
            "ok": True,
            "file_id": created["id"],
            "web_view_link": created.get("webViewLink", ""),
            "name": created.get("name", filename),
        }

    return await asyncio.get_event_loop().run_in_executor(None, _do)


async def drive_search(creds, query: str, max_results: int = 10) -> dict:
    """Search files by name (uses scope drive.file → only bot-created files)."""

    def _do():
        service = _build_service(creds)
        safe = query.replace("'", "\\'")
        q = f"name contains '{safe}' and trashed = false"
        result = (
            service.files()
            .list(q=q, pageSize=max_results, fields="files(id, name, webViewLink, mimeType)")
            .execute()
        )
        return {
            "ok": True,
            "files": [
                {
                    "id": f["id"],
                    "name": f["name"],
                    "web_view_link": f.get("webViewLink", ""),
                    "mime_type": f.get("mimeType", ""),
                }
                for f in result.get("files", [])
            ],
        }

    return await asyncio.get_event_loop().run_in_executor(None, _do)


def register(registry):
    for name, schema in DRIVE_TOOLS_SCHEMA.items():
        fn = {"drive_upload_text": drive_upload_text, "drive_search": drive_search}[name]
        registry.register(
            name=name,
            description=schema["description"],
            parameters=schema["parameters"],
            required=schema["required"],
            fn=fn,
        )
