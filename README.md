# R.I.Z.E — Telegram AI Yordamchi

R.I.Z.E — Telegram orqali ishlaydigan AI yordamchi bot. Bosqichma-bosqich quriladi.
Hozirgi versiya: **Bosqich 1** (AI suhbat — Google Gemini).

## Talablar

- Windows 10/11
- Python 3.11+
- PostgreSQL 15+

## O'rnatish

### 1. PostgreSQL sozlash

`psql` orqali quyidagi buyruqlarni bajaring:

```sql
CREATE USER rize_user WITH PASSWORD 'your_strong_password';
CREATE DATABASE rize_bot OWNER rize_user;
CREATE DATABASE rize_bot_test OWNER rize_user;
```

### 2. Telegram bot tokenini olish

1. Telegram'da [@BotFather](https://t.me/BotFather) ni oching
2. `/newbot` buyrug'ini yuboring
3. Bot nomini va username'ini bering
4. Olingan tokenni saqlab qo'ying

### 3. Loyihani sozlash

```powershell
git clone <repo-url> rize_bot
cd rize_bot

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

Copy-Item .env.example .env
notepad .env
```

`.env` faylini to'ldiring:
- `BOT_TOKEN` — BotFather'dan olingan token
- `DB_PASSWORD` — siz tanlagan parol
- `SUPPORT_USERNAME` — sizning Telegram username (`@` siz)
- `GEMINI_API_KEY` — Google AI Studio'dan olinadi (https://aistudio.google.com/apikey)

Testlar uchun `.env.test` ni ham yarating:

```powershell
Copy-Item .env.example .env.test
notepad .env.test
```

`.env.test` da `DB_NAME=rize_bot_test` qilib o'zgartiring.

## Ishlatish

### Botni ishga tushirish

```powershell
.venv\Scripts\activate
python -m src.main
```

Telegram'da botingizga `/start` yuboring.

### Testlar

```powershell
pytest -v
```

### Linter

```powershell
ruff check .
ruff format .
```

## Loyiha tuzilishi

```
rize_bot/
├── src/
│   ├── main.py              # ishga tushirish nuqtasi
│   ├── config.py            # .env o'qish
│   ├── logger.py            # logging
│   ├── database/            # DB pool, schema, repository
│   ├── handlers/            # Telegram handler'lari
│   ├── keyboards/           # inline klaviaturalar
│   └── locales/             # foydalanuvchi matnlari
├── tests/                   # pytest testlar
├── logs/                    # log fayllar
├── docs/                    # spec va plan hujjatlari
├── .env                     # maxfiy konfiguratsiya
├── requirements.txt
└── README.md
```

## Bosqichlar (roadmap)

- ✅ **Bosqich 0** — Loyiha skeleti, DB, foydalanuvchilar, asosiy menyu
- ✅ **Bosqich 1** — AI suhbat (Google Gemini)
- ⏳ Bosqich 2 — Ovoz xabarlari + transkripsiya
- ⏳ Bosqich 3 — Google OAuth
- ⏳ Bosqich 4 — Google Calendar
- ⏳ Bosqich 5 — Gmail
- ⏳ Bosqich 6 — Google Drive
- ⏳ Bosqich 7 — Production deployment

## Litsenziya

Shaxsiy loyiha.
