# R.I.Z.E — Bosqich 0 Dizayn Hujjati

**Sana:** 2026-05-16
**Status:** Tasdiqlangan, joriy etishga tayyor
**Loyiha:** R.I.Z.E — Telegram AI yordamchi bot

---

## 1. Maqsad va Doirasi (Scope)

### 1.1. Maqsad

R.I.Z.E — bu ommaviy Telegram bot bo'lib, kelajakda AI suhbat, ovoz xabarlari transkripsiyasi va Google xizmatlari (Calendar, Gmail, Drive) integratsiyasini taqdim etadi. Loyiha bosqichma-bosqich quriladi.

**Bosqich 0 ning maqsadi:** Ishlaydigan Telegram bot skeletini yaratish — keyingi bosqichlar uchun mustahkam, kengaytirilishi mumkin bo'lgan asos.

### 1.2. Umumiy yo'l xaritasi (roadmap)

| Bosqich | Mazmuni | Vaqt |
|---|---|---|
| **0** | Loyiha skeleti, DB, foydalanuvchilar, asosiy menyu | 1 hafta |
| 1 | AI suhbat (matn), kontekst tarixi | 1-2 hafta |
| 2 | Ovoz xabarlari → transkripsiya → AI javob | 1 hafta |
| 3 | Google OAuth (har bir foydalanuvchi uchun) | 1-2 hafta |
| 4 | Google Calendar tool | 1-2 hafta |
| 5 | Gmail tool | 1-2 hafta |
| 6 | Google Drive tool | 1 hafta |
| 7 | Production deployment, monitoring, rate limiting | 1 hafta |

**Eslatma:** Admin paneli loyiha bo'yicha hech qachon ishlatilmaydi.

### 1.3. Bosqich 0 ga KIRADI

- Python loyihasi to'liq strukturasi (modulli arxitektura)
- Konfiguratsiya tizimi (`.env` orqali)
- Logging tizimi (konsol + aylanuvchi fayl)
- PostgreSQL ulanishi va `users` jadvali
- `/start` buyrug'i — foydalanuvchini DB ga avtomatik qo'shadi/yangilaydi
- Interaktiv asosiy menyu (inline tugmalar)
- 2 ta to'liq ishlaydigan bo'lim: `⚙️ Sozlamalar`, `ℹ️ Yordam`
- 5 ta stub (placeholder) bo'lim: AI suhbat, Ovoz, Kalendar, Gmail, Drive — "🔒 Tez orada"
- Xato boshqaruvi (markazlashgan error handler)
- Foydalanuvchi botni bloklasagina `is_blocked` ni yangilash
- Birlik testlari (unit tests) — `pytest`
- README — to'liq o'rnatish va ishga tushirish qo'llanmasi

### 1.4. Bosqich 0 ga KIRMAYDI

- AI / LLM integratsiyasi (Bosqich 1)
- Ovoz xabarlari (Bosqich 2)
- Google OAuth / Calendar / Gmail / Drive (Bosqichlar 3-6)
- Admin paneli (loyiha umuman ishlatmaydi)
- Ko'p tillilik (faqat o'zbek; til maydoni DB da bor, lekin tanlash UI yo'q)
- Rate limiting (Bosqich 7)
- Docker / docker-compose (toza Python ishlatamiz)
- Webhook (long polling ishlatamiz)
- Production deployment (Bosqich 7)

---

## 2. Texnologiyalar Steki

| Komponent | Tanlov | Versiya | Sabab |
|---|---|---|---|
| Til | Python | 3.11+ | Modern async sintaksis, tip izohlari |
| Telegram | `python-telegram-bot` | 21.x | Barqaror, async, yaxshi hujjatlangan |
| DB | PostgreSQL | 15+ | Ishonchli, kelajakdagi bosqichlar uchun mos |
| DB driver | `asyncpg` | 0.29+ | Async PostgreSQL driver, ORM kerak emas |
| Config | `python-dotenv` | 1.0+ | `.env` fayllarni o'qish standarti |
| Logging | Standart `logging` + `RotatingFileHandler` | — | Tashqi kutubxona kerak emas |
| Testlar | `pytest` + `pytest-asyncio` | so'nggi | Async testlar uchun standart |
| Linter | `ruff` | so'nggi | Tezkor linter + formatter |

**Qarorlar va tartib:**

- **SQLAlchemy yo'q.** Bosqich 0 da faqat 1 ta jadval (`users`) bor. ORM keraksiz murakkablik. SQLAlchemy kerak bo'lganda (Bosqich 1 da AI suhbat tarixi yoki Bosqich 3 da OAuth tokenlar bilan) qo'shamiz.
- **Alembic yo'q.** Schema bot ishga tushganda `CREATE TABLE IF NOT EXISTS` orqali boshqariladi. Migratsiya tizimi keyingi bosqichlarda kiritamiz.
- **Web-framework yo'q.** Bosqich 3 da Google OAuth uchun FastAPI qo'shamiz. Hozir kerak emas.
- **Docker yo'q.** Foydalanuvchi tanlovi bo'yicha — toza Python + lokal PostgreSQL.

---

## 3. Ma'lumotlar Bazasi Sxemasi

### 3.1. `users` jadvali

```sql
CREATE TABLE IF NOT EXISTS users (
    telegram_id     BIGINT PRIMARY KEY,
    username        VARCHAR(64),
    first_name      VARCHAR(128),
    last_name       VARCHAR(128),
    language_code   VARCHAR(8) DEFAULT 'uz',
    is_blocked      BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    last_active_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at);
```

### 3.2. Maydonlar tavsifi

| Maydon | Tavsif |
|---|---|
| `telegram_id` | Telegram'ning ID si. Primary key. Alohida `id` maydon kerak emas. |
| `username` | Telegram username (`@username`). `NULL` bo'lishi mumkin. |
| `first_name` | Telegram profilidan. `NULL` bo'lishi mumkin (kamdan-kam). |
| `last_name` | Telegram profilidan. Ko'pincha `NULL`. |
| `language_code` | Bosqich 0 da har doim `'uz'`. Kelajakda foydalanuvchi tanlovi uchun. |
| `is_blocked` | `TRUE` agar foydalanuvchi botni Telegram'da bloklasa (`Forbidden` xato keladi). |
| `created_at` | Birinchi marta `/start` bosgan vaqt. |
| `last_active_at` | Oxirgi xabar/buyruq vaqti. Har faollik vaqtida yangilanadi. |

### 3.3. Schema boshqaruvi

- `src/database/schema.sql` — barcha `CREATE TABLE` skriptlari
- Bot ishga tushganda `pool.py` ichidagi `init_schema()` funksiyasi avtomatik bajaradi
- `IF NOT EXISTS` ishlatilgani uchun ko'p marta xavfsiz chaqirsa bo'ladi

---

## 4. Loyiha Strukturasi

```
rize_bot/
├── .env                          # (git'ga qo'shilmaydi)
├── .env.example                  # namuna
├── .gitignore
├── README.md
├── requirements.txt
├── pyproject.toml                # ruff sozlamalari
├── src/
│   ├── __init__.py
│   ├── main.py                   # botni ishga tushirish nuqtasi
│   ├── config.py                 # .env o'qish va Config klassi
│   ├── logger.py                 # logging sozlamalari
│   ├── database/
│   │   ├── __init__.py
│   │   ├── pool.py               # asyncpg connection pool, init_schema
│   │   ├── schema.sql            # CREATE TABLE skriptlari
│   │   └── users.py              # users repository (CRUD)
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py              # /start
│   │   ├── menu.py               # asosiy menyu callback router
│   │   ├── settings.py           # ⚙️ Sozlamalar
│   │   ├── help.py               # ℹ️ Yordam
│   │   ├── stubs.py              # AI/Ovoz/Calendar/Gmail/Drive "tez orada"
│   │   ├── fallback.py           # tanilmagan matn
│   │   └── errors.py             # markazlashgan error handler
│   ├── keyboards/
│   │   ├── __init__.py
│   │   └── main_menu.py          # InlineKeyboardMarkup yaratuvchi funksiyalar
│   └── locales/
│       ├── __init__.py
│       └── uz.py                 # barcha matnlar bir joyda
├── logs/                         # log fayllar (git'ga qo'shilmaydi)
└── tests/
    ├── __init__.py
    ├── conftest.py               # pytest fixtures (test DB, mock bot)
    ├── test_config.py
    ├── test_users_repo.py
    ├── test_handlers.py
    └── test_keyboards.py
```

### 4.1. Modullarning roli

- **`main.py`** — `Application` ni quradi, handlerlarni ro'yxatga oladi, polling boshlaydi.
- **`config.py`** — `Config` klassi: BOT_TOKEN, DB ma'lumotlari, log darajasi va h.k. Majburiy maydonlar yo'q bo'lsa `ValueError` ko'taradi.
- **`logger.py`** — `setup_logger()` funksiyasi; konsol + fayl handlerlari.
- **`database/pool.py`** — `asyncpg.Pool` yaratish, `init_schema()`, `get_pool()`.
- **`database/users.py`** — `upsert_user()`, `get_user()`, `mark_blocked()`, `touch_last_active()`.
- **`handlers/`** — har bir handler alohida fayl, `main.py` da ro'yxatga olinadi.
- **`keyboards/main_menu.py`** — `build_main_menu()`, `build_back_button()` funksiyalari.
- **`locales/uz.py`** — barcha matnlar konstanta sifatida (`WELCOME_MSG`, `HELP_MSG`, `COMING_SOON` va h.k.).

---

## 5. Foydalanuvchi Oqimi (UX)

### 5.1. `/start` — birinchi marta

```
1. Telegram'dan kelgan User obyektidan ma'lumotlarni oladi
2. users.upsert_user(...) — DB ga qo'shadi yoki yangilaydi
3. Welcome xabar + asosiy menyu yuboradi
```

**Salomlashish matni (`locales/uz.py:WELCOME_MSG`):**

```
👋 Assalomu alaykum, {first_name}!

Men — R.I.Z.E, sizning shaxsiy AI yordamchingiz.

Hozir men hali rivojlanish bosqichidaman.
Yaqin orada quyidagi imkoniyatlar qo'shiladi:

🤖 AI bilan suhbat
🎤 Ovozli xabarlar
📅 Google Kalendar
✉️ Gmail
📁 Google Drive

Pastdagi tugmalardan foydalaning 👇
```

### 5.2. Asosiy menyu (inline keyboard)

```
[🤖 AI bilan suhbat]
[🎤 Ovozli xabar]
[📅 Kalendar]    [✉️ Gmail]
[📁 Drive]       [⚙️ Sozlamalar]
[ℹ️ Yordam]
```

**Callback data nomlari** (handlerlar uchun kerak):

| Tugma | callback_data |
|---|---|
| 🤖 AI bilan suhbat | `stub:ai` |
| 🎤 Ovozli xabar | `stub:voice` |
| 📅 Kalendar | `stub:calendar` |
| ✉️ Gmail | `stub:gmail` |
| 📁 Drive | `stub:drive` |
| ⚙️ Sozlamalar | `menu:settings` |
| ℹ️ Yordam | `menu:help` |
| ⬅️ Orqaga | `menu:main` |

### 5.3. Stub tugma bosilganda

`answer_callback_query` orqali pop-up alert:
```
🔒 Bu funksiya tez orada qo'shiladi
```
Xabar matni o'zgartirilmaydi, menyu joyida qoladi.

### 5.4. `⚙️ Sozlamalar` bosilganda

Xabar matni (edit_message_text):
```
⚙️ Sozlamalar

👤 Profil:
ID: {telegram_id}
Ism: {first_name}
Username: @{username}
Til: 🇺🇿 O'zbekcha
Ro'yxatdan o'tgan: {created_at:%Y-%m-%d}
```
Tugma: `[⬅️ Orqaga]`

**Holatlar:**
- Agar `username` `NULL` bo'lsa — `Username: yo'q` deb ko'rsatiladi
- Agar `last_name` bor bo'lsa — ism qatorida birga ko'rsatiladi: `Ism: {first_name} {last_name}`

### 5.5. `ℹ️ Yordam` bosilganda

```
ℹ️ Yordam

R.I.Z.E — AI asosida ishlaydigan Telegram yordamchi bot.

Buyruqlar:
/start — botni qayta ishga tushirish
/help — yordam

Savol yoki taklif bo'lsa: @{SUPPORT_USERNAME}

Versiya: {APP_VERSION}
```
Tugma: `[⬅️ Orqaga]`

### 5.6. `⬅️ Orqaga` bosilganda

`edit_message_text` orqali asosiy menyuga qaytadi (yangi xabar yubormaydi).

### 5.7. Tanilmagan matn (buyruq emas)

```
Hozircha men faqat tugmalar orqali ishlayman.
Asosiy menyuga qaytish uchun /start bosing.
```

### 5.8. `/help` buyrug'i

`ℹ️ Yordam` tugmasi bilan bir xil natija.

---

## 6. Konfiguratsiya va Xavfsizlik

### 6.1. `.env.example`

```env
# Telegram
BOT_TOKEN=your_bot_token_from_botfather

# PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=rize_bot
DB_USER=rize_user
DB_PASSWORD=change_this_strong_password

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/rize_bot.log

# App
APP_VERSION=0.1.0
SUPPORT_USERNAME=your_username
```

### 6.2. Qarorlar

- `.env` git'ga qo'shilmaydi (`.gitignore` da)
- `.env.example` repository'da, haqiqiy qiymatlarsiz
- Majburiy maydonlar (`BOT_TOKEN`, DB ma'lumotlari) yo'q bo'lsa, bot ishga tushganda `ValueError` bilan to'xtaydi (silent fail emas)
- DB parol log'larda hech qachon ko'rinmaydi
- Bot token log'larda maskalanadi (faqat oxirgi 4 ta belgi ko'rsatiladi)
- Foydalanuvchi yozgan matn SQL'ga to'g'ridan-to'g'ri qo'shilmaydi — har doim `asyncpg` parametrlangan so'rovlari (`$1`, `$2`, ...)

### 6.3. `.gitignore`

```
.env
.venv/
__pycache__/
*.pyc
logs/
.pytest_cache/
.ruff_cache/
*.egg-info/
```

---

## 7. Logging

### 7.1. Sozlamalar

| Joy | Daraja | Format |
|---|---|---|
| Konsol | INFO+ | Qisqartirilgan, rangli (agar terminal qo'llab-quvvatlasa) |
| `logs/rize_bot.log` | DEBUG+ | To'liq format: `vaqt | daraja | modul | xabar` |

**Format namunasi:**
```
2026-05-16 14:23:15 | INFO  | handlers.start | User 123456 started bot (new=true)
```

**Fayl rotatsiyasi:** `RotatingFileHandler`, har 10 MB da, 5 ta backup saqlanadi.

### 7.2. Loglanadigan hodisalar

| Hodisa | Daraja |
|---|---|
| Bot ishga tushdi | INFO |
| Bot to'xtadi (graceful shutdown) | INFO |
| DB pool yaratildi | INFO |
| Schema initsializatsiya qilindi | INFO |
| Yangi foydalanuvchi ro'yxatdan o'tdi | INFO |
| Tugma bosildi (kim, qaysi callback_data) | DEBUG |
| Foydalanuvchi botni bloklasi | INFO |
| Telegram API xatosi (retry ishlatilgan) | WARNING |
| DB xatosi | ERROR |
| Kutilmagan exception | ERROR + to'liq stacktrace |

### 7.3. Maxfiy ma'lumotlar

Hech qachon loglanmaydi:
- `BOT_TOKEN` (to'liq holatda)
- `DB_PASSWORD`
- Foydalanuvchi yozgan xabar matni (faqat hodisalar loglanadi: "matn yubordi", lekin matn emas)

---

## 8. Xato Boshqaruvi

### 8.1. Markazlashgan error handler

`handlers/errors.py` da `error_handler(update, context)` funksiyasi — `Application.add_error_handler(...)` orqali ro'yxatga olinadi.

**Vazifalari:**
1. Exception ni to'liq log'ga yozadi (stacktrace bilan)
2. Foydalanuvchiga umumiy xabar yuboradi (texnik tafsilotlarsiz)

**Foydalanuvchi ko'radigan xabar:**
```
⚠️ Kutilmagan xato yuz berdi. Iltimos, qayta urinib ko'ring.
Agar muammo davom etsa, /start bosing.
```

### 8.2. Maxsus holatlar

| Holat | Reaktsiya |
|---|---|
| `telegram.error.Forbidden` (foydalanuvchi bloklagan) | `users.mark_blocked(telegram_id)`, xabar yuborilmaydi |
| Eski `callback_query` (stale tugma) | Pop-up: "Bu menyu eskirgan, /start bosing" |
| DB ulanish uzilgan (`asyncpg.PostgresError`) | 3 marta exponential backoff bilan qayta urinish (1s, 2s, 4s). Agar muvaffaqiyatsiz — ERROR log va botning to'xtashi (Bosqich 0 da auto-restart yo'q, foydalanuvchi qo'lda qayta ishga tushiradi; Bosqich 7 da systemd/supervisor qo'shiladi) |
| Telegram API rate limit (`RetryAfter`) | `python-telegram-bot` o'zi boshqaradi (built-in retry) |

### 8.3. Polling rejimi

Bosqich 0 da **long polling** ishlatamiz:
- Lokal mashinada port forwarding kerak emas
- Webhook setup'siz darhol ishga tushiriladi
- Production'da (Bosqich 7) webhook'ga o'tamiz

```python
application.run_polling(allowed_updates=Update.ALL_TYPES)
```

---

## 9. Testlar

### 9.1. Test fayllar

| Fayl | Mazmuni |
|---|---|
| `tests/conftest.py` | Fixtures: test DB pool, har test boshida `TRUNCATE users` |
| `tests/test_config.py` | `.env` o'qish, majburiy maydonlar yo'q bo'lsa xato |
| `tests/test_users_repo.py` | `upsert_user`, `get_user`, `mark_blocked`, `touch_last_active` |
| `tests/test_handlers.py` | `/start` handler — yangi foydalanuvchi DB ga qo'shiladimi |
| `tests/test_keyboards.py` | Asosiy menyu tartibi, `callback_data` qiymatlari |

### 9.2. Test bazasi

- Alohida PostgreSQL DB: `rize_bot_test`
- `conftest.py` har test boshida `TRUNCATE TABLE users RESTART IDENTITY`
- Test config — `.env.test` yoki environment variable `RIZE_ENV=test`

### 9.3. Qoplama (coverage)

- Bosqich 0 maqsadi: **70%+**
- Keyingi bosqichlarda: 80%+

### 9.4. Manual smoke test checklist

Bosqich 0 tugaganida quyidagilarni qo'lda tekshiramiz:

1. ✅ `/start` yangi foydalanuvchi sifatida — menyu chiqadi, DB da yozuv paydo bo'ladi
2. ✅ `/start` mavjud foydalanuvchi sifatida — `last_active_at` yangilanadi, yangi yozuv yaratilmaydi
3. ✅ Har 5 ta stub tugmasi — "tez orada" pop-up ko'rsatadi
4. ✅ `⚙️ Sozlamalar` — to'g'ri profil ma'lumotlari
5. ✅ `ℹ️ Yordam` — yordam matni va versiya raqami
6. ✅ `⬅️ Orqaga` — asosiy menyuga qaytadi (yangi xabar emas, edit)
7. ✅ Tasodifiy matn yozish — fallback xabar
8. ✅ Bot to'xtatib qayta ishga tushirilsa — foydalanuvchilar saqlanadi
9. ✅ Bot bloklanganda (botni Telegram'da bloklang va xabar yuborishga urinib ko'ring) — `is_blocked = TRUE`

---

## 10. Ishlab Chiqish va Yetkazib Berish

### 10.1. Bir martalik sozlash (Windows)

1. **Python 3.11+** o'rnatilgan bo'lsin (https://www.python.org/downloads/)
2. **PostgreSQL 15+** o'rnating (https://www.postgresql.org/download/windows/)
3. PostgreSQL'da 2 ta DB yarating:
   ```sql
   CREATE DATABASE rize_bot;
   CREATE DATABASE rize_bot_test;
   CREATE USER rize_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE rize_bot TO rize_user;
   GRANT ALL PRIVILEGES ON DATABASE rize_bot_test TO rize_user;
   ```
4. **BotFather** dan token oling: https://t.me/BotFather → `/newbot`
5. `.env.example` ni `.env` ga ko'chirib, qiymatlarni to'ldiring
6. Virtual muhit yarating:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

### 10.2. Kundalik buyruqlar

| Buyruq | Vazifa |
|---|---|
| `python -m src.main` | Botni ishga tushirish |
| `pytest -v` | Barcha testlar |
| `pytest tests/test_users_repo.py -v` | Bitta fayl testlari |
| `ruff check .` | Linter |
| `ruff format .` | Avtomatik formatlash |

### 10.3. `requirements.txt`

```
python-telegram-bot==21.6
asyncpg==0.29.0
python-dotenv==1.0.1
pytest==8.3.3
pytest-asyncio==0.24.0
ruff==0.6.9
```

### 10.4. Bosqich 0 tugaganligi mezonlari (Definition of Done)

- ✅ `python -m src.main` xatosiz ishga tushadi
- ✅ DB ulanish o'rnatiladi, `users` jadval avtomatik yaratiladi
- ✅ Telegram'da `/start` bosilganda welcome + menyu chiqadi
- ✅ Yangi foydalanuvchi DB ga yoziladi (`upsert_user`)
- ✅ Mavjud foydalanuvchining `last_active_at` yangilanadi
- ✅ Barcha 7 ta tugma kutilgandek ishlaydi (2 ta to'liq, 5 ta stub)
- ✅ Foydalanuvchi botni bloklasa, `is_blocked = TRUE`
- ✅ `pytest` — barcha testlar yashil (70%+ qoplama)
- ✅ `ruff check .` — xatosiz
- ✅ Manual smoke test — 9 banddan hammasi ✅
- ✅ `README.md` — to'liq o'rnatish va ishga tushirish qo'llanmasi

---

## 11. Keyingi Qadam

Ushbu dizayn tasdiqlangach, `writing-plans` skill'i orqali batafsil **implementatsiya plani** yoziladi. Plan har bir fayl uchun aniq topshiriqlar va kod yozish tartibini belgilaydi.
