# R.I.Z.E — Bosqich 7 Dizayn: Production Deployment

**Sana:** 2026-05-16
**Status:** Tasdiqlangan

## 1. Doirasi

**KIRADI:**
- `Dockerfile` — bot uchun (multi-stage, slim)
- `docker-compose.yml` — bot + PostgreSQL bitta stack'da
- `.dockerignore`
- Windows uchun `run.ps1` skripti (oson ishga tushirish)
- `Makefile` (cross-platform buyruqlar)
- Production checklist va README yangilash

**KIRMAYDI:**
- Cloud deployment (AWS/GCP/DigitalOcean) — alohida hujjat
- Webhook (long polling qoladi — sodda va ishonchli)
- HTTPS reverse proxy (lokal deployment uchun shart emas; cloud'da nginx + certbot kerak)

## 2. Docker arxitekturasi

- **bot konteyner:** Python 3.12-slim + `requirements.txt`. Polling rejimi. OAuth callback port (8080) ochiq.
- **postgres konteyner:** `postgres:16-alpine`. Volume orqali ma'lumotlar saqlanadi.
- **network:** ichki Docker network — bot postgres'ga `db` host orqali ulanadi.

## 3. Konfiguratsiya

`.env` Docker tomonidan o'qiladi (volume-mount yoki `env_file:`). `DB_HOST=db` (postgres konteyner nomi).

## 4. Sozlamalar tartibi

```
Production .env:
  DB_HOST=db                            # docker-compose service name
  OAUTH_CALLBACK_HOST=0.0.0.0           # accept external connections
  GOOGLE_REDIRECT_URI=https://your-domain.com/oauth/callback  # cloud
  LOG_LEVEL=INFO
```

## 5. DoD

- ✅ `docker compose up` — bot + DB ko'tariladi
- ✅ Botga Telegram'da yozish ishlaydi
- ✅ Volume'da ma'lumotlar saqlanadi (restart ham yo'qotmaydi)
- ✅ Health check — `/health` endpoint
- ✅ README'da production qadamlar
