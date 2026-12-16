# 🪺 Nestwork

> **Every community deserves a Nestwork.**
> An open, multi-tenant REST API that lets any small community (a student club, a bootcamp, an NGO, a high-school class) run its own alumni network in minutes.

Release 0 of a web-services course project. Alumni platforms such as Hivebrite, Graduway, Almabase and PeopleGrove are paid, closed and built for big universities. LinkedIn keeps its career data for paid partners. Nestwork is an **open API first**, free for small communities.

| | |
|---|---|
| **API (live)** | https://nestwork-api.vercel.app → Swagger at [/swagger-ui](https://nestwork-api.vercel.app/swagger-ui) |
| **Web app (live)** | https://nestwork-xi.vercel.app ("Demo login" as `demo@nestwork.test`) |
| **Docs** | [`docs/`](docs): class diagram, architecture, deployment guide, OpenAPI spec, Insomnia collection, Q&A brief |

*Hosting: API and web app on Vercel, PostgreSQL on Neon. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).*

## What's inside

| Module | Highlights |
|---|---|
| **Security** | Google sign-in (OAuth 2.0 authorization code + OpenID Connect), own JWT access (15 min) and rotating refresh tokens (7 days), **TOTP 2FA** (RFC 6238) with hashed single-use backup codes, per-community roles |
| **Communities & trust** | Multi-tenant (one DB, `community_id` everywhere), cohorts, invite codes, **vouching** (2 vouches verify a member), owner / admin / member |
| **Profiles & directory** | Career timeline, skills / "wants to learn", search + filters + pagination |
| **Mentorship** | Ranked mentor suggestions with a **transparent score** (skills 50 + industry 20 + city 15 + cohort 15) and an explanation |
| **Opportunities & events** | Jobs / internships / freelance board with referrals; events, idempotent RSVP, `.ics` calendar export |
| **Map & stats** | Members geocoded by city (OpenStreetMap Nominatim) shown on a Leaflet map; community statistics |
| **Developer platform** | Per-community **API keys** (stored hashed, rate-limited), **HMAC-signed webhooks**, public read-only endpoints |
| **REST maturity** | JSON **and XML** (content negotiation), **HATEOAS** `_links`, pagination, consistent errors, versioned URLs, OpenAPI/Swagger |

## Run it locally

Prerequisites: Python 3.12 (3.10+ works), Node.js 20+, and optionally Docker.

### Option A: quick start (SQLite, no Docker)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # set ENABLE_DEV_LOGIN=1 for demo sign-in without Google
flask --app app db upgrade
flask --app app seed     # 5 fictional communities, ~40 fictional members
flask --app app run --port 5001
```
```bash
cd frontend
cp .env.example .env     # VITE_API_URL=http://localhost:5001, VITE_DEMO_LOGIN=1
npm install && npm run dev      # http://localhost:5173
```
Open http://localhost:5173, click **Continue as demo user** (`demo@nestwork.test`). Swagger UI: http://localhost:5001/swagger-ui

### Option B: Docker (API + PostgreSQL)
```bash
docker compose up --build        # API on http://localhost:8000, Postgres on 5432
docker compose exec api flask --app app seed
```

### Tests
```bash
cd backend && pytest -q          # 31 tests: auth/2FA, tenancy, roles, vouching, matching, API keys, webhooks, XML, HATEOAS…
```
Live check against the deployed API: `python live_check.py` (15 checks).
GitHub Actions runs the tests and the frontend build on every push ([.github/workflows/ci.yml](.github/workflows/ci.yml)).

### Enable real Google sign-in
1. Google Cloud Console → *APIs & Services* → *Credentials* → **OAuth client ID** (Web application).
2. Authorized redirect URI: `http://localhost:5001/api/v1/auth/google/callback` (and `https://nestwork-api.vercel.app/api/v1/auth/google/callback` in production).
3. Put `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` in `backend/.env`. Scopes used: `openid email profile` (no Google verification review needed).

## Repository layout
```
backend/    Flask + flask-smorest API (models/, schemas/, resources/, services/, migrations/, tests/, seed.py, Dockerfile)
frontend/   React + Vite + Tailwind + Leaflet web app
docs/       class diagram, architecture, deployment guide, OpenAPI spec, Insomnia collection, plan, AI log, report, presentation
```
The very first commit (tag `classroom-baseline`) is the **unchanged classroom code**: `git diff classroom-baseline` shows everything that was added on top. Two classroom bugs were fixed on the way: `StudentSchema.items` should have been `reports`, and `PUT /report/<id>` crashed when it created a report without `student_id`.

## API at a glance
Base path `/api/v1` · about 95 operations on 45 paths · full list in Swagger or [docs/openapi.json](docs/openapi.json) (import it into Insomnia).

```
POST /auth/exchange · /auth/2fa/{setup,enable,verify,disable} · /auth/refresh · /auth/logout   GET /auth/google/login
GET|PATCH /me · /me/experiences · PUT /me/skills · GET /me/communities · /me/mentorships · /users/{id}
GET|POST /communities · GET|PATCH|DELETE /communities/{slug} · /cohorts · /invitations · /join · /stats · /map
GET /communities/{slug}/members · PATCH|DELETE …/members/{user_id} · POST …/members/{user_id}/vouch
GET /communities/{slug}/mentors · POST …/mentorships · PATCH /mentorships/{id}
GET|POST /communities/{slug}/opportunities · GET|PATCH|DELETE /opportunities/{id}
GET|POST /communities/{slug}/events · /events/{id} · PUT|DELETE /events/{id}/rsvp · GET /events/{id}/calendar.ics
GET|POST /communities/{slug}/api-keys · /webhooks · POST …/webhooks/{id}/test
GET /public/communities/{slug}/opportunities|events        (X-API-Key)
```
Try content negotiation: `curl -H "Accept: application/xml" http://localhost:5001/api/v1/communities`

### Verifying a webhook (receiver side)
```python
import hmac, hashlib
def valid(secret, timestamp, body, signature_header):
    mac = hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest("sha256=" + mac, signature_header)   # headers: X-Nestwork-Timestamp, X-Nestwork-Signature
```

## Roadmap
R1 messaging, notifications, LinkedIn import · R2 AI mentor matching, admin analytics (paid), white-label · R3 mobile app, donations, MCP / AI-assistant access · R4 recruiter talent marketplace (B2B), "Sign in with Nestwork".

> All demo communities, people and jobs are **fictional**. Names like INSAT or TBS appear only as the schools clubs belong to, and imply no endorsement.
