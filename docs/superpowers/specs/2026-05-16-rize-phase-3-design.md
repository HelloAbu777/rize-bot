# R.I.Z.E — Bosqich 3 Dizayn: Google OAuth

**Sana:** 2026-05-16
**Status:** Tasdiqlangan

## 1. Doirasi

**KIRADI:**
- Foydalanuvchi "🔐 Google ulash" tugmasini bossa, OAuth oqimi boshlanadi
- Bot foydalanuvchiga Google auth URL'ini yuboradi (state=user_id)
- Foydalanuvchi brauzer orqali Google'ga kiradi, ruxsat beradi
- Google bizning lokal callback'ga redirekt qiladi (`http://localhost:8080/oauth/callback?code=...&state=...`)
- Bot kodlardan access_token va refresh_token oladi, DB ga shifrlangan holda saqlaydi
- `/disconnect` buyrug'i — tokenlarni o'chirish
- Sozlamalar: foydalanuvchining bog'langanligi ko'rsatiladi
- Scope: `calendar`, `gmail.send`, `gmail.readonly`, `drive.file` (kelajakdagi bosqichlar uchun)

**KIRMAYDI:**
- Google API'larni ishlatish (Bosqich 4-6 da)
- Production deployment (Bosqich 7)
- Token expiry handling tugagan bo'lsa (refresh logic Bosqich 4 da kerak bo'ladi)

**Cheklov:** Hozir lokal `http://localhost:8080` callback ishlatamiz. Production'da public HTTPS URL kerak.

## 2. Texnologiyalar

| Paket | Maqsadi |
|---|---|
| `google-auth-oauthlib>=1.2` | OAuth flow |
| `google-api-python-client>=2.0` | (Bosqich 4-6 uchun) |
| `fastapi>=0.115` | Callback server |
| `uvicorn>=0.32` | ASGI server |
| `cryptography>=43` | Token shifrlash (Fernet) |

## 3. DB sxema (yangi jadval)

```sql
CREATE TABLE IF NOT EXISTS google_tokens (
    user_id              BIGINT PRIMARY KEY REFERENCES users(telegram_id) ON DELETE CASCADE,
    encrypted_access     TEXT NOT NULL,
    encrypted_refresh    TEXT NOT NULL,
    scopes               TEXT NOT NULL,
    expires_at           TIMESTAMPTZ NOT NULL,
    connected_at         TIMESTAMPTZ DEFAULT NOW(),
    updated_at           TIMESTAMPTZ DEFAULT NOW()
);
```

## 4. Arxitektura

```
src/
├── google/
│   ├── __init__.py
│   ├── oauth.py            # auth URL generation, code exchange
│   └── tokens.py           # encrypt/decrypt, save/load
├── database/
│   ├── schema.sql          # google_tokens qo'shiladi
│   └── google_tokens.py    # CRUD
├── handlers/
│   ├── google_link.py      # "Google ulash" → URL yuborish
│   └── google_disconnect.py # /disconnect → tokens o'chirish
├── webserver.py            # FastAPI app + /oauth/callback
└── main.py                 # bot polling + uvicorn parallel
```

## 5. Konfiguratsiya

```env
# Google OAuth
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:8080/oauth/callback
OAUTH_CALLBACK_HOST=127.0.0.1
OAUTH_CALLBACK_PORT=8080

# Token shifrlash
TOKEN_ENCRYPTION_KEY=...  # Fernet key (32 byte base64)
```

`TOKEN_ENCRYPTION_KEY` generatsiyasi:
```python
from cryptography.fernet import Fernet
Fernet.generate_key().decode()
```

## 6. UX oqimi

```
1. Foydalanuvchi → [🔐 Google ulash] bosadi
2. Bot → state=encrypt(user_id), auth_url generatsiya qiladi
3. Bot → foydalanuvchiga yuboradi:
   "Google akkauntingizni ulash uchun ushbu havoladan o'ting:
    https://accounts.google.com/o/oauth2/v2/auth?..."
4. Foydalanuvchi → brauzer orqali kiradi, ruxsat beradi
5. Google → http://localhost:8080/oauth/callback?code=...&state=...
6. FastAPI callback:
   - state ni dekript qilib user_id chiqaradi
   - code ni access_token + refresh_token ga almashtiradi
   - DB ga shifrlangan holda saqlaydi
   - Brauzer'ga "✅ Bog'lanish muvaffaqiyatli! Telegram'ga qayting." sahifasini ko'rsatadi
7. Foydalanuvchi Telegram'ga qaytadi, /start yuboradi (yoki keyingi xabar)
   - Sozlamalarda "Google: ✅ Bog'langan" ko'rinadi
```

**Yo'q variant:** Foydalanuvchi tasodifan boshqa account bilan kirsa — yangi tokenlar eskisini almashtiradi.

## 7. Xato boshqaruvi

| Xato | Reaktsiya |
|---|---|
| State signature noto'g'ri | Brauzerda: "Noto'g'ri so'rov" |
| Token exchange fail | Brauzerda: "Xatolik, qayta urinib ko'ring" |
| User Google'da rad etsa (`?error=access_denied`) | Brauzerda: "Bekor qilindi" |
| DB save fail | Brauzerda: "Texnik xato" + log ERROR |

## 8. Xavfsizlik

- State token signed va vaqt cheklovi (10 daqiqa)
- Tokenlar DB'da Fernet bilan shifrlangan (AES-128-CBC + HMAC)
- `TOKEN_ENCRYPTION_KEY` `.env` da, hech qachon kodda emas
- Callback URL faqat `127.0.0.1` (tashqi tarmoqdan kirib bo'lmaydi)

## 9. Testlar

- `tests/test_google_oauth.py` — state encode/decode, auth URL format
- `tests/test_google_tokens.py` — encrypt/decrypt round-trip, DB save/load
- `tests/test_handlers_google_link.py` — URL generatsiya, foydalanuvchiga yuborish

## 10. DoD

- ✅ "Google ulash" tugmasi auth URL yuboradi
- ✅ Brauzer'da Google sahifasi ochiladi
- ✅ Ruxsat berilgach, brauzerda muvaffaqiyat sahifasi
- ✅ DB'da `google_tokens` yozuvi shifrlangan
- ✅ `/disconnect` ishlaydi
- ✅ Sozlamalarda ulanish holati ko'rsatiladi
- ✅ Avtomatik testlar yashil
