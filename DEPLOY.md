# Railway Deploy — TeachMe

Bu hujjat `learn_us` monorepo'ni Railway'da ishga tushirish uchun to‘liq yo‘riqnoma.
Bitta Railway **project** ichida 4 ta service bo‘ladi:

| #   | Service             | Manba                        | Vazifasi                              |
| --- | ------------------- | ---------------------------- | ------------------------------------- |
| 1   | **PostgreSQL**      | Railway plugin               | Asosiy ma'lumotlar bazasi             |
| 2   | **Redis**           | Railway plugin               | Cache va Celery broker                |
| 3   | **teachme-api**     | GitHub repo, root `apps/api` | Django + DRF backend                  |
| 4   | **teachme-web**     | GitHub repo, root `apps/web` | Next.js frontend                      |

---

## 0. Avvalgi tayyorgarlik

1. Railway hisob: <https://railway.app> (GitHub orqali kirish).
2. GitHub'da repo: `SultonovDilshod/learn_us` (allaqachon mavjud).
3. **Railway CLI** (avtomatik env-setup uchun zarur):
   ```bash
   npm i -g @railway/cli
   railway login            # browserda autentifikatsiya
   ```

---

## Avtomatik env setup (CLI orqali — tavsiya)

Loyihada quyidagi yordamchi fayllar mavjud:

| Fayl                              | Vazifasi                                                          |
| --------------------------------- | ----------------------------------------------------------------- |
| `scripts/gen-secrets.sh`          | `DJANGO_SECRET_KEY`, `JWT_SIGNING_KEY`, `ADMIN_PASSWORD` generatsiya |
| `scripts/railway-setup.sh`        | Railway CLI orqali api/web service env'ni avtomatik to‘ldiradi    |
| `apps/api/.env.railway.example`   | API service uchun barcha env namunasi                             |
| `apps/web/.env.railway.example`   | Web service uchun barcha env namunasi                             |

**Tartib (1–4 bo‘limlardagi service'larni yaratgandan keyin):**

```bash
# Repo ildizida bir martalik:
railway link                                # to'g'ri Railway project'ni tanlang

# 1) API service variables (secrets avto, DATABASE_URL/REDIS_URL reference):
./scripts/railway-setup.sh api --service teachme-api

# 2) API public URL paydo bo'lgach, web service variables:
API_URL=https://<api-service>.up.railway.app \
  ./scripts/railway-setup.sh web --service teachme-web

# 3) Web public URL paydo bo'lgach, api'ga CORS/CSRF qo'shish:
CORS_ORIGINS=https://<web-service>.up.railway.app \
CSRF_TRUSTED_ORIGINS=https://<web-service>.up.railway.app \
  ./scripts/railway-setup.sh api --service teachme-api --force
```

Skript shularni qiladi:
- `python -c "import secrets"` orqali kuchli secret'larni avto-yaratadi
- `${{Postgres.DATABASE_URL}}` / `${{Redis.REDIS_URL}}` reference'larini verbatim yuboradi (runtime'da Railway plugin qiymatlariga aylanadi)
- Mavjud variable'larni qaytadan yozmaydi (`--force` bilan majburlash mumkin)
- Yakunda `ADMIN_EMAIL` + avto-generatsiya qilingan `ADMIN_PASSWORD`'ni chiqaradi — **darhol saqlab qo‘ying**

Agar dashboard'dan qo‘lda kiritmoqchi bo‘lsang, `apps/api/.env.railway.example` va `apps/web/.env.railway.example` fayllarini namuna sifatida ishlat.

Faqat secrets generatsiya qilmoqchi bo‘lsangiz:
```bash
./scripts/gen-secrets.sh > .secrets.local        # gitignored
cat .secrets.local
```

---

## 1. Yangi Railway Project yaratish

1. Railway dashboard → **New Project** → **Deploy from GitHub repo**.
2. `SultonovDilshod/learn_us` ni tanlang.
3. Railway avtomatik bitta service yaratadi — uni **bekor qiling** yoki keyin nomini o'zgartirasiz. Biz alohida 2 ta service ochamiz (api va web).

---

## 2. PostgreSQL plugin qo‘shish

1. Project ichida **+ New** → **Database** → **Add PostgreSQL**.
2. Railway avtomatik `DATABASE_URL` env'ini taqdim etadi.
3. Plugin nomi: `Postgres` (default).

## 3. Redis plugin qo‘shish

1. **+ New** → **Database** → **Add Redis**.
2. Railway avtomatik `REDIS_URL` taqdim etadi.

---

## 4. **teachme-api** service (Django)

### 4.1. Service yaratish
1. **+ New** → **GitHub Repo** → `learn_us`.
2. Service nomini `teachme-api` deb belgilang.
3. **Settings → Source**:
   - **Root Directory**: `apps/api`
   - **Watch Paths**: `apps/api/**`
   - **Branch**: `main` (yoki `claude/teachme-platform-setup-fPyQZ`)
4. **Settings → Build**: avtomatik `NIXPACKS` (railway.json'dan o'qiladi).

### 4.2. Environment Variables
Variables tab'iga qo‘yiladi (Postgres va Redis pluginlardan **reference variables** tanlash kerak):

```
DJANGO_SETTINGS_MODULE = teachme.settings.prod
DJANGO_SECRET_KEY      = <50+ tasodifiy belgi>
DJANGO_DEBUG           = 0
JWT_SIGNING_KEY        = <yana 50+ tasodifiy belgi>

DATABASE_URL           = ${{Postgres.DATABASE_URL}}
REDIS_URL              = ${{Redis.REDIS_URL}}

# Web service URL (5-bosqichdan keyin to'ldiring)
CORS_ORIGINS           = https://teachme-web-production.up.railway.app
CSRF_TRUSTED_ORIGINS   = https://teachme-web-production.up.railway.app

# Default super-admin
ADMIN_EMAIL            = admin@teachme.app
ADMIN_PASSWORD         = <kuchli parol — birinchi loginda almashtiriladi>

# Email (ixtiyoriy — keyin to'ldiring)
EMAIL_HOST             =
EMAIL_PORT             = 587
EMAIL_HOST_USER        =
EMAIL_HOST_PASSWORD    =
EMAIL_USE_TLS          = 1
DEFAULT_FROM_EMAIL     = noreply@teachme.app

# Google OAuth (ixtiyoriy)
GOOGLE_OAUTH_CLIENT_ID     =
GOOGLE_OAUTH_CLIENT_SECRET =

# Telegram bot (ixtiyoriy)
TELEGRAM_BOT_TOKEN     =
```

> **Eslatma:** `DJANGO_SECRET_KEY` va `JWT_SIGNING_KEY` uchun mana shu komandadan foydalaning:
> ```bash
> python -c "import secrets; print(secrets.token_urlsafe(64))"
> ```

### 4.3. Networking
1. **Settings → Networking → Generate Domain**.
2. Public URL paydo bo‘ladi: `teachme-api-production.up.railway.app`.
3. Bu URL'ni eslab qoling — web service'ga kerak bo‘ladi.

### 4.4. Birinchi deploy
1. **Deploy** tugmasini bosing yoki main'ga push qiling.
2. Logs'ga qarang. `railway.json` startCommand birin-ketin shularni bajaradi:
   - `migrate --noinput`
   - `loaddata` (taxonomy fixtures)
   - `seed_admin` (Argon2 hashlangan super-admin yaratadi)
   - `gunicorn` ishga tushadi
3. Health check: `https://<api>.up.railway.app/api/v1/health` → `{"status":"ok"}`.
4. Swagger UI: `https://<api>.up.railway.app/api/schema/swagger-ui/`.

---

## 5. **teachme-web** service (Next.js)

### 5.1. Service yaratish
1. **+ New** → **GitHub Repo** → `learn_us` (yana bir marta).
2. Service nomi: `teachme-web`.
3. **Settings → Source**:
   - **Root Directory**: `apps/web`
   - **Watch Paths**: `apps/web/**`
   - **Branch**: `main` (yoki kerakli branch).

### 5.2. Environment Variables

```
NEXT_PUBLIC_API_URL         = https://teachme-api-production.up.railway.app/api/v1
NEXT_PUBLIC_DEFAULT_LOCALE  = uz
NODE_ENV                    = production
```

> `NEXT_PUBLIC_API_URL`'ga 4.3-bosqichdagi haqiqiy api URL'ni yozing va oxirida **`/api/v1`** bo‘lishini tekshiring.

### 5.3. Networking
1. **Settings → Networking → Generate Domain**.
2. URL: `teachme-web-production.up.railway.app`.
3. Bu URL'ni `teachme-api`ning `CORS_ORIGINS` va `CSRF_TRUSTED_ORIGINS`iga qo‘shing va api'ni qayta deploy qiling.

### 5.4. Birinchi deploy
1. `railway.json` build: `npm install && npm run build`.
2. Start: `npm run start` (PORT'ni Railway o‘zi taqdim etadi).
3. `https://<web>.up.railway.app/uz` ochilishi kerak.

---

## 6. Birinchi loginda parolni almashtirish

1. `/uz/login` → `ADMIN_EMAIL` + `ADMIN_PASSWORD` bilan kiring.
2. `must_change_password=True` flag tufayli `/uz/settings`'ga yo‘naltiriladi.
3. Yangi parolni belgilang.

---

## 7. Custom domain (ixtiyoriy)

1. `teachme-web` → **Settings → Networking → Custom Domain** → masalan, `teachme.uz`.
2. DNS provider'da `CNAME` yozuvi qo‘shing — Railway ko‘rsatadi.
3. Web ishga tushgach, api uchun ham subdomen bering: `api.teachme.uz`.
4. Api Variables'ida yangilang:
   ```
   CORS_ORIGINS         = https://teachme.uz
   CSRF_TRUSTED_ORIGINS = https://teachme.uz,https://api.teachme.uz
   SECURE_HSTS_SECONDS  = 31536000
   ```

---

## 8. Tez-tez uchraydigan muammolar

### 8.1. `DisallowedHost`
Logda `Invalid HTTP_HOST header` xatosi — `prod.py` Railway domain'ini avtomatik qabul qiladi, lekin custom domain ishlatsangiz `ALLOWED_HOSTS` ga qo‘shing:
```
ALLOWED_HOSTS = teachme.uz,api.teachme.uz
```

### 8.2. `CSRF verification failed`
`CSRF_TRUSTED_ORIGINS` ga frontend URL'ni `https://...` formatida (slash'siz) qo‘shing va api'ni redeploy qiling.

### 8.3. `IntegrityError: duplicate key` (loaddata)
Fixtures qayta yuklansa bo‘ladi, bu zararli emas. `railway.json` startCommand'ida `|| true` bilan to‘sib qo‘yilgan.

### 8.4. CORS xatosi browserda
`teachme-api` Variables'da `CORS_ORIGINS` aynan web URL bo‘lishi kerak (oxirida slash YO‘Q):
```
CORS_ORIGINS = https://teachme-web-production.up.railway.app
```

### 8.5. Static fayllar 404 qaytarsa
Build paytida `collectstatic` ishlaganini tekshiring (`railway.json` buildCommand'da bor). `whitenoise` middleware aktiv bo‘lishi kerak (`base.py` da qo‘shilgan).

### 8.6. Next.js `Module not found` build paytida
`apps/web` ichida workspace deps yo‘q, lekin agar `@teachme/api-types` import qilsangiz Railway alohida service'da uni ko‘rmaydi. Bu paketlar hozircha web tomondan chaqirilmaydi.

---

## 9. CLI orqali tezda boshqarish

```bash
# Loglar
railway logs --service teachme-api
railway logs --service teachme-web

# Bir martalik komanda (masalan, parolni reset)
railway run --service teachme-api python manage.py changepassword admin@teachme.app

# Variables ko'rish
railway variables --service teachme-api

# Lokal dev'ni Railway db'ga ulash
railway run --service teachme-api python manage.py shell
```

---

## 10. Keyingi qadamlar

- **Worker service** qo‘shish (Celery): yana bir service, root `apps/api`, startCommand `celery -A teachme worker -l info`. Variables'da `CELERY_TASK_ALWAYS_EAGER=0`.
- **Cron jobs**: Railway'da Cron service yarating (masalan, kunlik streak hisoblash).
- **Monitoring**: Sentry (`SENTRY_DSN` env qo‘shing va `sentry-sdk[django]` o‘rnatib middleware'ga ulashtiring).
- **Backup**: Railway Pro plan'da Postgres avtomatik backup mavjud; Hobby plan uchun `pg_dump` cron'ga qo‘ying.

---

## 11. Qisqa checklist (qiluvchi sifatida)

- [ ] Railway project yaratdim
- [ ] Postgres plugin qo‘shdim
- [ ] Redis plugin qo‘shdim
- [ ] `teachme-api` service: root = `apps/api`, env to‘ldirdim, public domain berdim
- [ ] Health check `/api/v1/health` → 200
- [ ] `teachme-web` service: root = `apps/web`, `NEXT_PUBLIC_API_URL` to‘ldirdim, public domain berdim
- [ ] `teachme-api`'ni qayta deploy qildim — `CORS_ORIGINS`/`CSRF_TRUSTED_ORIGINS` to‘ldirilgan
- [ ] `/uz/` ochildi va landing statistika ko‘rsatdi
- [ ] Admin login + parolni almashtirish ishladi
- [ ] Admin panelda yangi infocard yaratdim → user dashboard'da ko‘rindi
