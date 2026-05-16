# R.I.Z.E — Bosqich 4-6 Dizayn: Google Tool'lar (Calendar, Gmail, Drive)

**Sana:** 2026-05-16
**Status:** Tasdiqlangan
**Oldingi:** [Bosqich 3](2026-05-16-rize-phase-3-design.md)

## 1. Maqsad

Foydalanuvchi Telegram'da yozadi:
- *"Ertaga 15:00 ga Davron bilan uchrashuv qo'sh"* → AI Calendar tool'ni chaqiradi
- *"Ahmadga rahmat xabari yubor"* → AI Gmail tool'ni chaqiradi
- *"Ushbu yozuvni Drive'ga saqla"* → AI Drive tool'ni chaqiradi

Gemini **function calling** orqali AI o'zi qaror qiladi qaysi tool'ni qachon chaqirish.

## 2. Bosqichlar bo'yicha bo'lib chiqarish

| Bosqich | Tool | Funksiya |
|---|---|---|
| 4 | Calendar | `calendar_create_event`, `calendar_list_events` |
| 5 | Gmail | `gmail_send`, `gmail_list_recent` |
| 6 | Drive | `drive_upload_text`, `drive_search` |

Lekin **kod jihatdan birgalikda yozamiz** (umumiy infrastructure — tool registry, credential loading, AI loop).

## 3. Arxitektura

```
src/
├── gauth/
│   └── credentials.py       # YANGI: token refresh, google API credentials
├── tools/
│   ├── __init__.py
│   ├── registry.py          # tool deklaratsiyasi + dispatch
│   ├── calendar.py          # Calendar tool functions
│   ├── gmail.py             # Gmail tool functions
│   └── drive.py             # Drive tool functions
├── ai/
│   └── client.py            # YANGILANADI: function calling support
└── handlers/
    └── ai_chat.py           # YANGILANADI: tool call loop
```

## 4. Tool registry pattern

Har tool — bitta Python funksiya + Gemini `FunctionDeclaration`:

```python
@tool(
    name="calendar_create_event",
    description="Foydalanuvchi kalendarida yangi uchrashuv yaratadi",
    parameters={
        "title": {"type": "string", "description": "Uchrashuv sarlavhasi"},
        "start_iso": {"type": "string", "description": "Boshlanish vaqti ISO 8601 da"},
        "duration_minutes": {"type": "integer", "description": "Davomiyligi, daqiqa"},
    },
)
async def calendar_create_event(creds, title: str, start_iso: str, duration_minutes: int) -> dict:
    ...
    return {"event_id": "...", "html_link": "..."}
```

Registry barcha tool'larni yig'adi va Gemini'ga `tools` parametri sifatida yuboradi.

## 5. AI chat loop (tool calling)

Yangi handler oqimi:

```
1. User text -> Gemini.chat_with_tools(history, text, tools=[...])
2. If Gemini returns function_call:
   a. Load creds for user (auto-refresh if expired)
   b. Execute tool function with args
   c. Send tool result back to Gemini
   d. Get final text response
3. Save user text + final response to DB
4. Send response + action panel
```

Agar foydalanuvchi Google'ga ulanmagan bo'lsa va AI tool chaqirsa:
```
Bot: "Bu amal Google akkauntingizni talab qiladi. Iltimos, [🔐 Google ulash] tugmasini bosing."
```

## 6. Credentials manager

`src/gauth/credentials.py`:
- `async def get_credentials(pool, cipher, user_id) -> google.oauth2.credentials.Credentials | None`
- Avtomatik refresh expired token (google-auth Library refresh()/run_in_executor)
- Yangi access_token DB'ga qaytariladi

## 7. Tool funksiyalar (qisqacha)

### Calendar
- `calendar_create_event(title, start_iso, duration_minutes, description="")` → event_id, html_link
- `calendar_list_events(time_min_iso=None, max_results=10)` → list of events

### Gmail
- `gmail_send(to, subject, body)` → message_id
- `gmail_list_recent(max_results=5, query="")` → list of message previews

### Drive
- `drive_upload_text(filename, content)` → file_id, web_view_link
- `drive_search(query, max_results=10)` → list of files

## 8. Konfiguratsiya

`.env` ga qo'shilmaydi — credentials allaqachon Bosqich 3 da.

## 9. Testlar

- `tests/test_tools_calendar.py` — mock google API
- `tests/test_tools_gmail.py` — mock google API
- `tests/test_tools_drive.py` — mock google API
- `tests/test_tool_registry.py` — register + dispatch
- `tests/test_ai_chat_tools.py` — tool call loop with mock Gemini

## 10. DoD

Har bosqich uchun:
- ✅ Tool funksiyalar mock'da ishlaydi
- ✅ AI matn -> tool chaqiriq -> javob loop ishlaydi
- ✅ Connected emas foydalanuvchi do'stona xabar oladi
- ✅ Testlar yashil
