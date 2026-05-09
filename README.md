# TeachMe — Smart Education & Memory Platform

Multilingual (uz / ru / en) educational platform for state security agencies, military
applicants, university applicants and independent learners. Provides infocards,
mnemonic flashcards, spaced repetition, tests, level / XP, challenges, articles
and proverbs, plus an admin panel.

## Stack

- **Backend:** Django 5 + Django REST Framework + PostgreSQL + Redis (Celery)
- **Frontend:** Next.js 14 (App Router) + TypeScript + Tailwind + shadcn/ui + next-intl
- **Monorepo:** `apps/api` (Python), `apps/web` (Node), `packages/*` (shared types & i18n)

## Layout

```
apps/api          Django + DRF backend
apps/web          Next.js frontend
packages/         shared TS types & i18n
docker-compose.yml
Makefile
```

## Quick start

```bash
cp .env.example .env
docker compose up -d postgres redis
make bootstrap          # install python + node deps
make migrate            # apply DB migrations
make seed               # taxonomy + admin + demo content
make dev                # start api (8000) and web (3000)
```

API: <http://localhost:8000/api/v1/>  •  Swagger: <http://localhost:8000/api/schema/swagger-ui/>
Web: <http://localhost:3000/uz>

## Default admin

`make seed` reads `ADMIN_EMAIL` / `ADMIN_PASSWORD` from `.env`, hashes the
password with Argon2 and creates a super-admin with `must_change_password=True`.
On first login the user is forced to change the password.

## Make targets

| target          | what it does                                |
| --------------- | ------------------------------------------- |
| `bootstrap`     | install python + node deps                  |
| `migrate`       | run Django migrations                       |
| `seed`          | seed taxonomy, admin, demo content          |
| `dev`           | run api + web in dev mode                   |
| `test`          | pytest + vitest                             |
| `lint`          | ruff + eslint                               |
| `types`         | regenerate `packages/api-types` from OpenAPI |

## Languages

Default UI language is **uz**. All user-facing strings are kept in
`apps/web/messages/{uz,ru,en}.json`. Domain content (infocards, articles, …)
stores its translations as a JSONB field of shape
`{"uz": "...", "ru": "...", "en": "..."}`.

## Phase scope

**MVP + Phase 2** — auth, profile, admin panel, infocard CRUD, learn flow, oddiy
testlar, level/XP, search/filter, mnemonic cards, spaced repetition (SM-2),
challenges, articles, proverbs, in-app & email notifications.

See `/root/.claude/plans/texnik-topshiriq-ixtisoslashtirilgan-ta-calm-swing.md`
for the full delivery plan.
