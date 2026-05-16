# R.I.Z.E — Telegram AI Yordamchi

R.I.Z.E — Google Gemini asosida ishlaydigan ko'p funksiyali Telegram bot:
matn va ovozli suhbat, Google Calendar/Gmail/Drive bilan integratsiya.

**Versiya:** 0.7.0 — barcha 8 bosqich tugadi 🎉

## Imkoniyatlar

- 💬 **AI suhbat** (matn) — Google Gemini 2.5 Flash, kontekst tarixi
- 🎙 **Ovoz xabarlar** — multimodal, bitta API chaqirig'ida transkripsiya + javob
- 🔐 **Google ulash** — har foydalanuvchi o'z akkauntini bog'laydi (OAuth 2.0)
- 📅 **Calendar** — AI uchrashuvlar yaratadi va ro'yxatlaydi
- ✉️ **Gmail** — AI xat yuboradi, oxirgi xatlarni o'qiydi
- 💾 **Drive** — AI fayllarni yuklaydi va qidiradi
- 🧹 **Tarixni tozalash** — tasdiqlash bilan
- 🐳 **Docker** orqali production deployment

## Talablar

- Python 3.11+ (yoki Docker)
- PostgreSQL 15+
- Telegram bot tokeni
- Google AI Studio API key (Gemini uchun)
- Google Cloud OAuth 2.0 Client (Calendar/Gmail/Drive uchun, ixtiyoriy)

## Tezkor boshlash (Docker)

```powershell
git clone <repo> rize_bot
cd rize_bot
Copy-Item .env.example .env
# .env'ni to'ldiring (tokens, parollar)
docker compose up -d
```

Bot avtomatik DB jadvallarni yaratadi.

## Lokal Python orqali ishga tushirish

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# PostgreSQL'da:
#   CREATE USER rize_user WITH PASSWORD 'parolingiz';
#   CREATE DATABASE rize_bot OWNER rize_user;
#   CREATE DATABASE rize_bot_test OWNER rize_user;

Copy-Item .env.example .env
notepad .env  # qiymatlarni to'ldiring

.\run.ps1 dev      # botni ishga tushirish
```

## `.env` muhim maydonlar

| O'zgaruvchi | Tavsif | Olish joyi |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | https://t.me/BotFather |
| `GEMINI_API_KEY` | Gemini API key | https://aistudio.google.com/apikey |
| `DB_PASSWORD` | PostgreSQL paroli | siz tanlaysiz |
| `SUPPORT_USERNAME` | Sizning Telegram username | — |
| `GOOGLE_CLIENT_ID` | OAuth Client ID | Google Cloud Console |
| `GOOGLE_CLIENT_SECRET` | OAuth Client Secret | Google Cloud Console |
| `TOKEN_ENCRYPTION_KEY` | Fernet kalit | `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"` |

### Google OAuth sozlash (Bosqich 3-6 uchun)

1. https://console.cloud.google.com/ → yangi loyiha
2. **APIs & Services** → quyidagilarni yoqing:
   - Google Calendar API
   - Gmail API
   - Google Drive API
3. **OAuth consent screen** → "External" → app ma'lumotlari
4. **Credentials** → **Create Credentials** → **OAuth client ID**
   - Type: **Web application**
   - Authorized redirect URIs: `http://localhost:8080/oauth/callback`
5. Client ID + Secret ni `.env` ga qo'ying

## Buyruqlar

| Buyruq | Vazifa |
|---|---|
| `.\run.ps1 dev` | Botni lokal Python orqali ishga tushirish |
| `.\run.ps1 docker` | Docker stack'ni ko'tarish (bot + DB) |
| `.\run.ps1 docker-down` | Docker stack'ni to'xtatish |
| `.\run.ps1 test` | Avtomatik testlar |
| `.\run.ps1 lint` | Lint + formatlash |

## Telegram'da foydalanish

- `/start` — botni boshlash, action panel'ni ko'rsatish
- Shunchaki yozing — AI javob beradi
- 🎙 Ovoz yuboring — transkripsiya + javob
- 🔐 **Google ulash** tugmasi — Google akkauntni bog'lash
- Yozing: *"Ertaga 15:00 ga uchrashuv qo'sh"* → AI Calendar'da yaratadi
- Yozing: *"Davron@example.com ga rahmat xabari yubor"* → AI Gmail'dan yuboradi
- Yozing: *"Bu yozuvni Drive'ga eslatma.txt nomi bilan saqla"* → AI Drive'ga yuklaydi
- 🧹 **Tarixni tozalash** — yangi suhbat boshlash
- `/disconnect` — Google akkauntni uzish
- `/help`, `/settings`

## Loyiha tuzilishi

```
rize_bot/
├── src/
│   ├── main.py              # bot + uvicorn entry
│   ├── config.py
│   ├── logger.py
│   ├── webserver.py         # FastAPI OAuth callback
│   ├── ai/                  # Gemini client, prompts, rate limiter
│   ├── database/            # asyncpg pool, schema, users, conversations, ...
│   ├── gauth/               # OAuth flow, encrypted token storage
│   ├── tools/               # Calendar, Gmail, Drive function tools
│   ├── handlers/            # Telegram handlers (start, ai_chat, voice, clear, ...)
│   ├── keyboards/           # Action panel, confirm dialog
│   └── locales/uz.py        # Barcha matnlar
├── tests/                   # pytest (62+ tests)
├── docs/superpowers/        # specs va plans (har bosqich uchun)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run.ps1
└── README.md
```

## Bosqichlar (roadmap)

- ✅ **Bosqich 0** — Loyiha skeleti, PostgreSQL, asosiy menyu
- ✅ **Bosqich 1** — AI suhbat (Gemini, kontekst tarixi)
- ✅ **Bosqich 2** — Ovoz xabarlar (multimodal)
- ✅ **Bosqich 3** — Google OAuth (FastAPI callback, encrypted tokens)
- ✅ **Bosqich 4** — Google Calendar tool (function calling)
- ✅ **Bosqich 5** — Gmail tool
- ✅ **Bosqich 6** — Google Drive tool
- ✅ **Bosqich 7** — Production deployment (Docker)

## Testlar

```powershell
.\run.ps1 test
```

62+ avtomatik test (unit + integration). PostgreSQL `rize_bot_test` bazasi kerak.

## Litsenziya

Shaxsiy loyiha.
