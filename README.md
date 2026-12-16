<div align="center">

# 🪺 Nestwork

**Every community deserves a Nestwork.**

An open, multi-tenant REST API that lets any small community (a student club, a bootcamp, an NGO, a school class) run its own alumni network.

[![CI](https://github.com/Haitham920/nestwork/actions/workflows/ci.yml/badge.svg)](https://github.com/Haitham920/nestwork/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-flask--smorest-000000?logo=flask)
![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-4169E1?logo=postgresql&logoColor=white)
![OpenAPI](https://img.shields.io/badge/OpenAPI-Swagger-85EA2D?logo=swagger&logoColor=black)

[**Web app**](https://nestwork-xi.vercel.app) · [**API**](https://nestwork-api.vercel.app) · [**Swagger UI**](https://nestwork-api.vercel.app/swagger-ui) · [**Docs**](docs)

<img src="docs/report/figures/dashboard.jpg" alt="Nestwork dashboard listing the user's communities" width="820">

</div>

## Why Nestwork

When people leave a club, a bootcamp or a volunteering programme, the link between them usually turns into a silent chat group. Alumni platforms (Hivebrite, Graduway, Almabase, PeopleGrove) are paid, closed and built for universities, and LinkedIn keeps its career data for approved partners.

Nestwork is **API first** and free for small communities. Its data is not pre-loaded: alumni and community admins create it through the API.

> **Try it:** open the [web app](https://nestwork-xi.vercel.app) and choose **Continue as demo user**. All demo communities, people and jobs are fictional.

## Features

| | |
|---|---|
| 🔐 **Security** | Google sign-in (OAuth 2.0 + OpenID Connect), own JWT access tokens (15 min) with rotating refresh tokens, **TOTP two-factor authentication** with backup codes |
| 🏘️ **Communities** | One account, many communities; per-community roles (owner, admin, member); cohorts, invitation codes, and **vouching** to verify newcomers |
| 👤 **Profiles & directory** | Career timeline, skills and "wants to learn", searchable directory with filters and pagination |
| 🤝 **Mentorship** | Mentors ranked by a **transparent score** (skills, industry, city, cohort), with an explanation for every point |
| 💼 **Opportunities & events** | Job and internship board with referrals; events with RSVP and `.ics` calendar export |
| 🗺️ **Map & stats** | Alumni map (OpenStreetMap + Leaflet, city level only) and community statistics |
| 🧩 **Developer platform** | Per-community **API keys** (hashed, rate-limited) and **HMAC-signed webhooks** |
| 🌐 **REST** | JSON **and XML** content negotiation, **HATEOAS** links, versioned URLs, uniform errors, OpenAPI docs |

## Screenshots

| Alumni map | Mentors with transparent score |
|---|---|
| <img src="docs/report/figures/map.jpg" alt="Alumni map" width="400"> | <img src="docs/report/figures/mentors.jpg" alt="Mentor ranking with score breakdown" width="400"> |

## Architecture

```
React web app (Vercel) ──┐
Communities' own sites ──┼──►  Nestwork REST API  ──►  PostgreSQL (Neon)
Future clients / AI      ┘     Flask + flask-smorest        │
                                       │                    └─ 19 tables, Alembic migrations
                                       ├─► Google OpenID Connect (sign-in)
                                       ├─► OpenStreetMap Nominatim (geocoding)
                                       └─► Webhooks to community servers (HMAC)
```

- **Backend:** Flask, flask-smorest (OpenAPI), Marshmallow, SQLAlchemy, Alembic, flask-jwt-extended, Authlib, pyotp
- **Frontend:** React, Vite, Tailwind CSS, Leaflet
- **Hosting:** Vercel (API as a Python serverless function and the web app) and Neon (PostgreSQL), both in Frankfurt
- **Data model:** see the [class diagram](docs/class-diagram.png) (19 tables) and [ARCHITECTURE.md](docs/ARCHITECTURE.md)

## API at a glance

Base path `/api/v1`, **66 operations on 45 paths**. The full reference is in [Swagger UI](https://nestwork-api.vercel.app/swagger-ui), and [docs/insomnia-collection.json](docs/insomnia-collection.json) is ready to import into Insomnia (environments: Live, Local, Docker).

| Area | Examples |
|---|---|
| Auth | `GET /auth/google/login` · `POST /auth/exchange` · `POST /auth/2fa/verify` · `POST /auth/refresh` |
| Profile | `GET/PATCH /me` · `/me/experiences` · `PUT /me/skills` |
| Communities | `GET/POST /communities` · `POST /communities/{slug}/join` · `/stats` · `/map` |
| Members | `GET /communities/{slug}/members?skill=python&city=Tunis` · `POST …/members/{id}/vouch` |
| Mentorship | `GET /communities/{slug}/mentors` · `POST …/mentorships` · `PATCH /mentorships/{id}` |
| Opportunities & events | `GET/POST …/opportunities` · `PUT /events/{id}/rsvp` · `GET /events/{id}/calendar.ics` |
| Developer | `POST …/api-keys` · `POST …/webhooks/{id}/test` · `GET /public/communities/{slug}/events` (`X-API-Key`) |

```bash
curl https://nestwork-api.vercel.app/api/v1/communities                                   # JSON
curl -H "Accept: application/xml" https://nestwork-api.vercel.app/api/v1/communities      # same resource as XML
```

## Run it locally

**Requirements:** Python 3.12 (3.10+ works), Node.js 20+, Docker optional.

<details open>
<summary><b>Quick start (SQLite, no Docker)</b></summary>

```bash
# API
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # ENABLE_DEV_LOGIN=1 enables the demo sign-in
flask --app app db upgrade
flask --app app seed                                  # 5 fictional communities, ~40 members
flask --app app run --port 5001                       # Swagger: http://localhost:5001/swagger-ui
```
```bash
# Web app
cd frontend
cp .env.example .env                                  # VITE_API_URL=http://localhost:5001
npm install && npm run dev                            # http://localhost:5173
```
</details>

<details>
<summary><b>Docker (API + PostgreSQL)</b></summary>

```bash
docker compose up --build                             # API on http://localhost:8000
docker compose exec api flask --app app seed
```
</details>

<details>
<summary><b>Real Google sign-in</b></summary>

1. Google Cloud Console → *APIs & Services* → *Credentials* → **OAuth client ID** (Web application).
2. Authorized redirect URI: `http://localhost:5001/api/v1/auth/google/callback`.
3. Put `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `backend/.env`. Scopes: `openid email profile`.
</details>

## Testing

```bash
cd backend && pytest -q        # 31 tests
python live_check.py           # 15 checks against the deployed API
```

The tests cover sign-in and 2FA, tenant isolation, roles, vouching, mentor matching, API keys and rate limits, webhook signatures, XML and HATEOAS. GitHub Actions runs them, plus the frontend build, on every push.

## Project structure

```
backend/     Flask API: models/, schemas/, resources/, services/, migrations/, tests/
frontend/    React web app
docs/        architecture, deployment guide, class diagram, OpenAPI spec, Insomnia collection,
             report (LaTeX), presentation, Q&A brief, planning log
```

The first commit (tag `classroom-baseline`) is the unchanged classroom code, so `git diff classroom-baseline` shows everything built on top of it.

## Documentation

| Document | Content |
|---|---|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Layers, multi-tenancy, login sequence, security summary |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Vercel + Neon setup, environment variables, live check |
| [class-diagram.png](docs/class-diagram.png) · [login-sequence.png](docs/login-sequence.png) | Data model and sign-in flow |
| [openapi.json](docs/openapi.json) | OpenAPI specification |
| [report/](docs/report) | Project report (LaTeX) |
| [QA_BRIEF.md](docs/QA_BRIEF.md) | How it works, with likely questions and answers |

<details>
<summary><b>Verifying a webhook (receiver side)</b></summary>

```python
import hmac, hashlib

def valid(secret, timestamp, body, signature_header):
    mac = hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest("sha256=" + mac, signature_header)
# headers: X-Nestwork-Timestamp, X-Nestwork-Signature
```
</details>

## Roadmap

| Release | Content |
|---|---|
| **R0** (this release) | Everything above |
| R1 | Messaging, e-mail and push notifications, LinkedIn import, more sign-in providers |
| R2 | AI mentor matching, admin analytics (paid tier), white-label branding |
| R3 | Mobile app, donations, MCP / AI-assistant access |
| R4 | Recruiter marketplace (B2B), "Sign in with Nestwork" |

## Author

**Haitham Maatar**, Web Services course project, January 2027.

<sub>Demo data is fictional. School names such as INSAT or TBS appear only as the schools that clubs belong to and imply no endorsement.</sub>
