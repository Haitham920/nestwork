# Deployment guide (free, no credit card)

Live setup (December 2026):

| Part | Host | URL |
|---|---|---|
| Web app (React) | Vercel project `nestwork` | https://nestwork-xi.vercel.app |
| API (Flask) | Vercel project `nestwork-api` (Python serverless function) | https://nestwork-api.vercel.app (Swagger: `/swagger-ui`) |
| Database | Neon project `red-star-36947414`, branch `production`, db `neondb` | (connection string only in Vercel env vars) |

Both Vercel projects are deployed from this repository with the Vercel CLI (`vercel deploy --prod` inside `backend/` and `frontend/`). Automatic deploys on GitHub pushes are turned off (root `vercel.json`), so the live site changes only when someone deploys on purpose.
The Docker image and [`render.yaml`](../render.yaml) remain as a second option for container hosts (Render, Cloud Run) and for `docker compose` locally.

## 1. Neon (PostgreSQL)
1. Schema: the Alembic migration `1de595eb0b18` was rendered to SQL (`flask db upgrade --sql`) and applied to Neon; `alembic_version` is stamped.
   Later migrations: `DATABASE_URL=<neon string> flask --app app db upgrade` from `backend/`.
2. Demo data: the output of `seed.py` was loaded into Neon (5 fictional communities, 41 fictional users). Re-running `flask --app app seed` against Neon is safe (idempotent).
3. Use the **pooled** connection string (host contains `-pooler`) for the serverless API.

## 2. API on Vercel (`backend/`)
Vercel detects Flask (`app.py` exports `app`) and runs it on Python 3.12. `.vercelignore` keeps the venv, tests and local DB out of the bundle. `backend/vercel.json` pins the function to **fra1 (Frankfurt)**, next to the Neon database (aws-eu-central-1): a list request takes about 0.4 s instead of 1.1 s from Washington.

`config.py` accepts any Postgres URL flavour and pins the psycopg2 driver (SQLAlchemy 2.1 defaults to psycopg 3, which is not installed).

Environment variables (Production):

| Variable | Value |
|---|---|
| `DATABASE_URL` | Neon pooled connection string |
| `SECRET_KEY`, `JWT_SECRET_KEY` | random, generated with `secrets.token_urlsafe(48)` (marked *sensitive*) |
| `FRONTEND_URL`, `CORS_ORIGINS` | `https://nestwork-xi.vercel.app` |
| `ENABLE_DEV_LOGIN` / `DEV_LOGIN_DOMAIN` | `1` / `nestwork.test`: one-click demo login, **only** for the fictional `@nestwork.test` accounts |
| `WEBHOOKS_ASYNC` | `0` (serverless functions must not leave background threads) |
| `FLASK_ENV` | `production` (refuses to start with the default secret) |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | from step 3 |

Add or change one: `cd backend; vercel env add NAME production`, then `vercel deploy --prod`.

Serverless notes: flask-limiter uses in-memory storage, so limits are per function instance (good enough for the demo; set `RATELIMIT_STORAGE_URI` to a Redis URL for strict limits). Migrations are not run at start-up (run them from a PC as in step 1).

## 3. Google OAuth client
1. console.cloud.google.com → new project → *Google Auth Platform / OAuth consent screen* (External, add yourself as a test user) → *Clients → Create client → Web application*.
2. **Authorized redirect URIs**: `https://nestwork-api.vercel.app/api/v1/auth/google/callback` (+ `http://localhost:5001/api/v1/auth/google/callback` for local tests).
3. `cd backend; vercel env add GOOGLE_CLIENT_ID production`, same for `GOOGLE_CLIENT_SECRET`, then `vercel deploy --prod`.

## 4. Web app on Vercel (`frontend/`)
Environment variables: `VITE_API_URL=https://nestwork-api.vercel.app`, `VITE_DEMO_LOGIN=1` (shows the demo login box). They are baked in at build time: redeploy after a change (`cd frontend; vercel deploy --prod`). `vercel.json` rewrites every path to `index.html` (SPA routing).

## 5. Demo day checklist
- Run the live check: `cd backend; python live_check.py` (15 checks: health, XML, CORS, demo-login guard, 401/404 rules, members, mentors, .ics, Swagger). All passed on 16 Dec 2026.
- Open https://nestwork-xi.vercel.app once a minute before presenting (the first request wakes the function and Neon; a few seconds at most).
- No Google needed for the demo: "Demo login" as `demo@nestwork.test` (owner) or `demo2@nestwork.test` (admin).
- Phone with the authenticator app, charged, for the 2FA demo.
