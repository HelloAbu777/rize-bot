# R.I.Z.E — Bosqich 1 Dizayn Hujjati: AI Suhbat

**Sana:** 2026-05-16
**Status:** Tasdiqlangan, joriy etishga tayyor
**Loyiha:** R.I.Z.E — Telegram AI yordamchi bot
**Oldingi:** [Bosqich 0](2026-05-16-rize-phase-0-design.md) (skelet, DB, asosiy menyu)

---

## 1. Maqsad va Doirasi (Scope)

### 1.1. Maqsad

Bosqich 1 da R.I.Z.E **doimo yoqilgan AI suhbatdoshi** bo'ladi:
- Har matn xabar AI ga yuboriladi (button kerak emas)
- AI Google Gemini orqali javob qaytaradi
- Suhbat tarixi DB da saqlanadi va kontekstda yuboriladi
- Har javob tagida tezkor harakatlar uchun inline tugmalar paneli

### 1.2. KIRADI

- Google Gemini API ulanishi (`google-genai` SDK, Flash modeli)
- Yangi DB jadvallari: `conversations`, `messages`
- Har matn xabar → AI ga yo'naltirish (`ai_chat_handler`)
- Oxirgi 200 ta xabarni kontekstda yuborish (sozlanadigan)
- Har AI javobi tagida 6 ta inline tugma paneli
- `Tarixni tozalash` — tasdiqlovchi tugma bilan
- 24 soat faollik bo'lmasa — avtomatik yangi suhbat
- Per-user rate limit: 20 xabar / daqiqa
- "Yozmoqda..." typing ko'rsatkichi
- Markdown formatlash (Telegram MarkdownV2 mos)
- AI xatosi uchun do'stona xato xabari
- Menyu strukturasi yangilanadi (Bosqich 0 dagi asosiy menyu o'rniga inline panel)
- `GEMINI_API_KEY`, `GEMINI_MODEL`, va boshqa env o'zgaruvchilari
- Testlar: 6 ta yangi test fayli, mock Gemini bilan

### 1.3. KIRMAYDI

- Tool use / function calling (Bosqich 4-6 da Calendar/Gmail/Drive uchun)
- Streaming javoblar (to'liq javob keladi)
- Suhbat tarixini foydalanuvchiga ko'rsatish (export, browse)
- Ovoz xabarlar (Bosqich 2)
- AI personality sozlamasi (bitta standart shaxsiyat)
- Foydalanuvchi tomonidan model tanlash
- Suhbatlar orasida o'tish UI

---

## 2. Texnologiyalar (Bosqich 0 ustiga)

### 2.1. Yangi paket

| Paket | Versiya | Maqsadi |
|---|---|---|
| `google-genai` | `>=1.0.0` | Gemini API rasmiy Python SDK |

### 2.2. `.env` yangi o'zgaruvchilari

```env
# Gemini AI
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
GEMINI_TIMEOUT_SECONDS=30
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_OUTPUT_TOKENS=2048

# Conversation
AI_HISTORY_LIMIT=200
AI_CONVERSATION_TIMEOUT_HOURS=24
AI_RATE_LIMIT_PER_MINUTE=20
```

### 2.3. Qarorlar

- **`google-genai` (yangi SDK)** — eski `google-generativeai` deprecated bo'lyapti
- **Model `.env` orqali** — kelajakda Flash → Pro yangilash oson
- **Rate limit per-user, in-memory** — DB orqali emas (tez), bot restart paytida tiklanadi (toza)
- **Per-conversation, per-user history** — har foydalanuvchining bir vaqtda bitta faol suhbati

---

## 3. Ma'lumotlar Bazasi Sxemasi

### 3.1. Yangi jadvallar

```sql
CREATE TABLE IF NOT EXISTS conversations (
    id              BIGSERIAL PRIMARY KEY,
    user_id         BIGINT NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    last_message_at TIMESTAMPTZ DEFAULT NOW(),
    is_active       BOOLEAN DEFAULT TRUE
);

CREATE INDEX IF NOT EXISTS idx_conversations_user_active
    ON conversations(user_id, is_active) WHERE is_active = TRUE;

CREATE TABLE IF NOT EXISTS messages (
    id              BIGSERIAL PRIMARY KEY,
    conversation_id BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            VARCHAR(10) NOT NULL,  -- 'user' yoki 'model'
    content         TEXT NOT NULL,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation_created
    ON messages(conversation_id, created_at);
```

### 3.2. Qoidalar

- Har foydalanuvchining bir vaqtda **bitta `is_active = TRUE`** suhbati
- `role` — faqat `'user'` yoki `'model'` (Gemini terminologiyasi)
- Eski suhbatlar **o'chirilmaydi**, faqat `is_active=FALSE` o'rnatiladi (kelajakda export uchun)
- Partial index — tez `WHERE is_active = TRUE` lookup uchun
- `ON DELETE CASCADE` — agar foydalanuvchi DB dan o'chirilsa, suhbatlari ham
- Schema `database/schema.sql` ga qo'shiladi, `init_schema()` avtomatik ishlaydi

---

## 4. Loyiha Strukturasi

### 4.1. Yangi va o'zgaruvchi fayllar

```
src/
├── ai/                              # YANGI papka
│   ├── __init__.py
│   ├── client.py                    # GeminiClient: chat() funksiyasi
│   ├── prompts.py                   # SYSTEM_PROMPT
│   └── rate_limiter.py              # RateLimiter (in-memory)
├── database/
│   ├── schema.sql                   # YANGILANADI (conversations, messages qo'shiladi)
│   ├── conversations.py             # YANGI: suhbat CRUD
│   └── users.py, pool.py            # o'zgarishsiz
├── handlers/
│   ├── ai_chat.py                   # YANGI: matn → AI yo'naltirgich
│   ├── clear.py                     # YANGI: tarix tozalash (tasdiq bilan)
│   ├── stubs.py                     # YANGILANADI: 4 ta yangi stub (calendar, gmail, drive, google_link)
│   ├── help.py                      # YANGILANADI: inline tugmalar bilan
│   ├── fallback.py                  # OLIB TASHLANADI (uning o'rnida ai_chat)
│   ├── errors.py                    # o'zgarishsiz (umumiy error handler yetarli)
│   └── start.py, menu.py, settings.py  # boshqa o'zgarishlar
├── keyboards/
│   ├── main_menu.py                 # YANGILANADI: build_action_panel() yangi funksiyasi
│   └── confirm.py                   # YANGI: tasdiqlovchi tugma
├── locales/
│   └── uz.py                        # YANGILANADI: AI matnlari, yangi tugmalar
├── config.py                        # YANGILANADI: GEMINI_* o'zgaruvchilari
└── main.py                          # YANGILANADI: AI client init, yangi handlerlar
```

### 4.2. Yangi modullarning roli

| Modul | Vazifasi |
|---|---|
| `ai/client.py` | `GeminiClient` klassi: `chat(history, user_message) -> str` |
| `ai/prompts.py` | `SYSTEM_PROMPT` konstantasi, R.I.Z.E shaxsiyati |
| `ai/rate_limiter.py` | `RateLimiter` klassi: `check(user_id) -> bool` |
| `database/conversations.py` | `get_or_create_active(pool, user_id, timeout_hours) -> dict`, `add_message(pool, conv_id, role, content)`, `get_recent_messages(pool, conv_id, limit) -> list[dict]`, `close_active(pool, user_id)` |
| `handlers/ai_chat.py` | Matn xabar → rate limit tekshirish → conversation olish → AI chaqirish → javob yuborish (inline keyboard bilan) |
| `handlers/clear.py` | `tarixni_tozalash` callback — tasdiqlovchi savol va tasdiqlangach `close_active` |
| `keyboards/main_menu.py` | `build_action_panel()` — har AI javobi tagida 6 ta inline tugma |
| `keyboards/confirm.py` | `build_clear_confirm()` — "Ha, tozalash" / "Yo'q" |

### 4.3. Olib tashlanadigan/eskirgan komponentlar

| Element | Holat | Sabab |
|---|---|---|
| `handlers/fallback.py` (`unknown_text_handler`) | OLIB TASHLANADI | Endi har matn AI ga boradi, "noma'lum" tushunchasi yo'q |
| `handlers/menu.py` (`back_to_main_menu`) | OLIB TASHLANADI | "Asosiy menyu" tushunchasi o'zgardi — har AI javob ostida action panel bor |
| `keyboards/main_menu.py: build_main_menu()` | OLIB TASHLANADI | Eski 7-tugmalik menyu o'rniga `build_action_panel()` |
| `keyboards/main_menu.py: build_back_keyboard()` | OLIB TASHLANADI | Endi "orqaga" kerak emas, action panel doim bor |
| `handlers/settings.py: settings_handler` (callback) | O'ZGARTIRILADI | `/settings` buyrug'iga aylanadi (action panel'da tugmasi yo'q) |
| `handlers/help.py: help_callback_handler` | SAQLANADI | `menu:help` callback action panel'dan ishlatiladi |

---

## 5. Foydalanuvchi Oqimi (UX)

### 5.0. Asosiy buyruqlar

| Buyruq | Vazifasi |
|---|---|
| `/start` | Welcome xabar + action panel |
| `/help` | Yordam matni + action panel (alternativ: action panel'dagi Yordam tugmasi) |
| `/settings` | Profil ma'lumotlari (Bosqich 0 dagi singari) + action panel |

### 5.1. `/start` yangi oqimi

```
Foydalanuvchi: /start
→ Bot DB ga: upsert_user (Bosqich 0 dagi singari)
→ Bot welcome xabari + action panel (6 ta tugma) yuboradi
```

**Welcome matni (yangilangan):**

```
👋 Assalomu alaykum, {first_name}!

Men — R.I.Z.E, sizning AI yordamchingiz.
Menga to'g'ridan-to'g'ri yozing, javob beraman.

Yaqin orada:
📅 Google Kalendar
✉️ Gmail
📁 Google Drive

Pastdagi tugmalar — tezkor harakatlar uchun.
```

Tagida: action panel (6 tugma).

### 5.2. Birinchi AI suhbati

```
Foydalanuvchi: Salom
→ Bot rate_limiter.check(user_id) → OK
→ Bot conversations.get_or_create_active(user_id) → conv_id
→ Bot messages.add_message(conv_id, "user", "Salom")
→ Bot "typing..." ko'rsatkichi
→ Bot ai_client.chat([], "Salom") (tarix bo'sh)
→ Bot messages.add_message(conv_id, "model", javob)
→ Bot foydalanuvchiga: javob + action panel
```

### 5.3. Davomli suhbat

```
Foydalanuvchi: Ertaga ob-havo qanday?
→ Bot get_recent_messages(conv_id, limit=200) → tarix
→ Bot ai_client.chat(tarix, "Ertaga ob-havo qanday?")
→ ...
```

### 5.4. Action panel (har AI javobi tagida)

```
[📅 Calendar]      [✉️ Gmail]
[💾 Drive]         [🔐 Google ulash]
[💡 Yordam]        [🧹 Tarixni tozalash]
```

**Callback data:**

| Tugma | callback_data | Hozirgi reaktsiya |
|---|---|---|
| 📅 Calendar | `stub:calendar` | Pop-up: "🔒 Tez orada qo'shiladi" |
| ✉️ Gmail | `stub:gmail` | Pop-up: "🔒 Tez orada qo'shiladi" |
| 💾 Drive | `stub:drive` | Pop-up: "🔒 Tez orada qo'shiladi" |
| 🔐 Google ulash | `stub:google_link` | Pop-up: "🔒 Tez orada qo'shiladi" |
| 💡 Yordam | `menu:help` | Yangi xabar: yordam matni |
| 🧹 Tarixni tozalash | `clear:confirm` | Yangi xabar: tasdiqlovchi savol |

### 5.5. Tarixni tozalash oqimi

```
Foydalanuvchi: [🧹 Tarixni tozalash] bosadi
→ Bot yangi xabar: "Suhbat tarixini o'chirishga aminmisiz?"
   [✅ Ha, tozalash]   [❌ Yo'q]
→ Foydalanuvchi: [✅ Ha, tozalash]
→ Bot conversations.close_active(user_id)
→ Bot xabarni o'zgartiradi: "✨ Suhbat tarixi tozalandi. Yangi suhbatni boshlashingiz mumkin."
→ Tagida: action panel
```

Agar [❌ Yo'q] bossa:
```
→ Bot xabarni o'zgartiradi: "Bekor qilindi."
→ Tagida: action panel
```

### 5.6. Avtomatik yangi suhbat (24 soat)

Foydalanuvchi yangi xabar yuborganda:
- `get_or_create_active` ichida tekshiriladi: faol suhbatning `last_message_at` 24 soatdan eskimi?
- Agar HA → eski suhbat `is_active=FALSE`, yangi yaratiladi
- Foydalanuvchi bilmaydi (silent), shunchaki yangi kontekst

### 5.7. Rate limit oshib ketsa

```
Foydalanuvchi: (21-chi xabar bir daqiqada)
→ Bot rate_limiter.check(user_id) → False
→ Bot: "⏱ Juda tez yozyapsiz. Iltimos, biroz kuting."
→ DB ga saqlanmaydi, Gemini chaqirilmaydi
→ Action panel ko'rsatilmaydi (xabar minimal)
```

### 5.8. Gemini xatosi

| Xato | Foydalanuvchiga | Log |
|---|---|---|
| Timeout (30s+) | "⚠️ AI hozir mavjud emas. Iltimos, biroz vaqtdan keyin qayta urinib ko'ring." | WARNING |
| Rate limit (429) | "⏱ Tizim band, biroz kuting." | WARNING + 5s retry |
| API key xato | Bot ishga tushmaydi (ValueError, config'da) | CRITICAL |
| Quota tugagan | "⚠️ AI hozir mavjud emas..." | ERROR |
| Boshqa | Umumiy error handler | ERROR |

Xato xabarlari ham action panel bilan keladi.

### 5.9. Uzun AI javobi (>4096 belgi)

Telegram cheklovi sababli avtomatik bir nechta xabarga bo'linadi. Faqat oxirgi xabar ostida action panel.

### 5.10. Boshqa Telegram media (rasm, fayl, sticker)

Hozirgi Bosqich 1 da qo'llab-quvvatlanmaydi:
```
→ Bot: "Hozir men faqat matn bilan ishlayman. Rasm/fayl yaqin orada qo'shiladi."
→ Tagida: action panel
```

---

## 6. AI Sozlamalari

### 6.1. System prompt

`src/ai/prompts.py`:

```python
SYSTEM_PROMPT = """Sen — R.I.Z.E, do'stona va aqlli AI yordamchisan.

Vazifang:
- Foydalanuvchi savollariga aniq va foydali javob berish
- O'zbek tilida tabiiy gaplashish (lekin foydalanuvchi boshqa tilda yozsa, o'sha tilda javob berish)
- Yengil va do'stona ohangda muloqot qilish

Cheklovlar:
- Sen haqiqiy odam emas, AI ekanligingni yashirma
- Aniq ma'lumot bermasa, "bilmayman" deyishdan tortinma
- Javoblar markdown formatida (Telegram MarkdownV2 mos)

Yaqin orada qo'shiladigan imkoniyatlar (hozir mavjud emas):
- Google Kalendar (uchrashuv yaratish, ko'rish)
- Gmail (xat yuborish, o'qish)
- Google Drive (fayl saqlash, qidirish)

Agar foydalanuvchi yuqoridagi narsalarni so'rasa, "bu funksiya tez orada qo'shiladi" deb ayting.
"""
```

### 6.2. Gemini chaqiruv parametrlari

| Parametr | Qiymat | Sabab |
|---|---|---|
| Model | `gemini-2.5-flash` (env) | Bepul daraja + tez |
| Temperature | `0.7` | Do'stona, biroz ijodiy |
| Max output tokens | `2048` | Uzun javoblar uchun |
| Timeout | 30s | Sekin network'larga moslashish |
| Safety settings | Standart | Default Google moderatsiyasi |

### 6.3. Tarix formati (Gemini'ga yuboriladigan)

```python
[
    {"role": "user", "parts": [{"text": "Salom"}]},
    {"role": "model", "parts": [{"text": "Assalomu alaykum!"}]},
    {"role": "user", "parts": [{"text": "Ertaga ob-havo qanday?"}]},
    # ...
]
```

System prompt — alohida `system_instruction` parametri orqali, har chaqiriqda.

---

## 7. Xato Boshqaruvi va Testlar

### 7.1. Xato turlari

| Xato | Reaktsiya | Daraja |
|---|---|---|
| Gemini timeout | Foydalanuvchiga: "AI hozir mavjud emas" | WARNING |
| Gemini rate limit (429) | 5s kuting, 1 marta retry | WARNING |
| Gemini API key xato | Bot ishga tushmaydi | CRITICAL |
| Quota tugagan | "AI mavjud emas" | ERROR |
| Per-user rate limit | "Juda tez yozyapsiz" | DEBUG |
| DB xato | Umumiy error handler | ERROR |

### 7.2. Testlar

| Fayl | Mazmuni |
|---|---|
| `tests/test_conversations_repo.py` | `get_or_create_active` (yangi + mavjud + 24h eski), `add_message`, `get_recent_messages` (limit 200), `close_active` |
| `tests/test_rate_limiter.py` | 20 ta o'tadi, 21-chi bloklanadi, 60s o'tgach yana ishlaydi, 2 ta foydalanuvchi alohida hisoblanadi |
| `tests/test_ai_client.py` | Mock Gemini bilan: matn format, history format, xatolar tutilishi |
| `tests/test_handlers_ai_chat.py` | Yangi matn → conversation yaratiladi, tarix saqlanadi, mock AI chaqiriladi, javob inline keyboard bilan |
| `tests/test_handlers_clear.py` | Tasdiqlash oqimi: "Tarixni tozalash" → tasdiq → close_active |
| `tests/test_keyboards.py` | YANGILANADI: `build_action_panel()` 6 ta tugma, to'g'ri callback_data |

### 7.3. Test fixtures (yangi)

`conftest.py` ga qo'shiladi:
- `clean_conversations` — har test boshida `TRUNCATE messages, conversations` (CASCADE)
- `mock_gemini` — `unittest.mock` orqali Gemini chaqirig'ini soxtalashtirish

### 7.4. Manual smoke test (Bosqich 1)

1. ✅ `/start` → welcome + 6 ta action tugmasi
2. ✅ "Salom" → AI javob + tugmalar
3. ✅ 3-4 ta savol → kontekst saqlanadi
4. ✅ "Calendar" tugmasi → "Tez orada" pop-up
5. ✅ "Tarixni tozalash" → tasdiq → tozalash → yangi suhbat
6. ✅ Tezda 21 ta xabar → 21-chiga "juda tez" ogohlantirishi
7. ✅ Internet uzilsa → "AI mavjud emas"
8. ✅ DB tekshirish: `conversations` va `messages` jadvallari
9. ✅ 24 soat pauzadan keyin: yangi conversation avtomatik
10. ✅ Rasm/fayl yuborish → "faqat matn" javob

---

## 8. Bosqich 1 Tugaganligi Mezonlari (Definition of Done)

- ✅ `python -m src.main` xatosiz ishga tushadi
- ✅ Yangi DB jadvallari avtomatik yaratiladi (`conversations`, `messages`)
- ✅ `/start` welcome + action panel chiqaradi
- ✅ Har matn AI ga yuboriladi va javob keladi
- ✅ Kontekst saqlanadi (2-3 ta savol bilan tasdiqlanadi)
- ✅ Tarixni tozalash tasdiq bilan ishlaydi
- ✅ Rate limit ishlaydi (21-chi xabarda blok)
- ✅ Gemini xato bo'lsa, foydalanuvchi do'stona xabar oladi
- ✅ Barcha avtomatik testlar yashil (eski 15 ta + yangi taxminan 20 ta)
- ✅ `ruff check .` toza
- ✅ `README.md` Bosqich 1 imkoniyatlari bilan yangilangan

---

## 9. Keyingi Qadam

Bu spec tasdiqlangach, `writing-plans` skill orqali batafsil implementatsiya plani yoziladi.
