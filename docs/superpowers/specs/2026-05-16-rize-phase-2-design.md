# R.I.Z.E — Bosqich 2 Dizayn: Ovoz Xabarlar

**Sana:** 2026-05-16
**Status:** Tasdiqlangan
**Oldingi:** [Bosqich 1](2026-05-16-rize-phase-1-design.md)

## 1. Doirasi

**KIRADI:**
- Telegram voice message (ogg/opus) → Gemini multimodal API
- Gemini bitta chaqiriqda: transkripsiya + javob (no separate STT)
- DB ga foydalanuvchi xabari sifatida `"🎙 [Audio]: <transkripsiya>"` saqlash
- UX: voice yuboradi → "🎙 Eshityapman..." typing → AI javob + action panel
- Audio fayl saqlanmaydi (faqat transkripsiya)
- Voice message rate limiter (matn bilan bir xil hisoblanadi)

**KIRMAYDI:**
- Audio fayl arxivi
- Voice javob (TTS) — faqat matn javob
- Boshqa audio (musiqa, ovozli xabar bo'lmagan audio fayl) — non-text qoladi
- Video messagelar

## 2. Texnologiya

- `google-genai` (allaqachon bor)
- `telegram.Voice` obyekti orqali audio yuklab olish
- MIME type: `audio/ogg` (Telegram standart)
- Gemini 2.5 Flash audio input qo'llab-quvvatlaydi

## 3. Arxitektura o'zgarishi

| Fayl | O'zgarish |
|---|---|
| `src/ai/client.py` | Yangi metod `chat_with_audio(history, audio_bytes, mime_type, user_text=None) -> tuple[str, str]` — qaytaradi (transkripsiya, AI javob) |
| `src/handlers/voice.py` | YANGI — voice message handler |
| `src/handlers/non_text.py` | OZGARTIRADI — voice filter olib tashlanadi (faqat rasm/sticker/document) |
| `src/main.py` | YANGI handler ro'yxatga olinadi |
| `src/locales/uz.py` | `VOICE_LISTENING_MSG`, `VOICE_TRANSCRIBED_PREFIX`, `VOICE_ERROR_MSG` |

## 4. UX oqimi

```
Foydalanuvchi: [voice yuboradi]
→ Bot rate_limiter.check() → OK
→ Bot "typing" + bonus: "🎙 Eshityapman..." (qisqa xabar)
→ Bot voice.get_file() → audio bytes
→ Bot Gemini chat_with_audio(history, bytes, "audio/ogg") → (transkripsiya, javob)
→ Bot DB: user="🎙 [Audio]: <transkripsiya>", model=javob
→ Bot foydalanuvchiga: "🎙 Sizning ovozingiz: <transkripsiya>\n\n<javob>" + action panel
```

Agar Gemini xato bersa:
```
→ Bot: "⚠️ Ovozni tushunolmadim. Iltimos, qayta urinib ko'ring yoki matn yozing."
```

## 5. Gemini multimodal API

`google-genai` da audio input:

```python
contents = [
    *history,  # text messages
    {
        "role": "user",
        "parts": [
            {"inline_data": {"mime_type": "audio/ogg", "data": audio_bytes}},
            {"text": "Iltimos, ushbu ovozni transkripsiya qilib, javob bering."},
        ],
    },
]
response = await client.aio.models.generate_content(...)
```

Bizning use case: Gemini transkripsiyani matnli prompt ichida qilsin. Sintaktik javob:

```
TRANSKRIPSIYA: <user gapi>

JAVOB: <AI ning normal javobi>
```

Bot bu javobni parse qilib alohida transkripsiya va javob ajratadi.

Alternativ: 2 ta chaqiriq (1 — transkripsiya, 2 — javob). Lekin biz 1 chaqiriq qilamiz — arzonroq va tez.

## 6. Testlar

- `tests/test_ai_client_audio.py` — mock Gemini: audio formatlash, parsing (TRANSKRIPSIYA + JAVOB)
- `tests/test_handlers_voice.py` — mock: voice download, AI chat, reply

## 7. DoD

- ✅ Telegram'da voice yuborib AI javob kelishi
- ✅ DB da `[Audio]: ...` ko'rinishida saqlanish
- ✅ Action panel javob ostida
- ✅ Xato holatlari ishlash
- ✅ Avtomatik testlar yashil
