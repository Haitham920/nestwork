# Nestwork — Project Plan (Release 0)

> **Every community deserves a Nestwork.**
> An open, multi-tenant REST API that lets any small community — a student club, a bootcamp, an NGO, a high-school class — run its own alumni network in minutes.

Status: **DRAFT — waiting for your approval.** Nothing gets built until you approve it.
Deadline: **January 15, 2027** (about 4 weeks from December 16, 2026).

---

## 0. Decisions so far

| Topic | Decision | One-line reason (for Q&A) |
|---|---|---|
| Idea | Alumni-as-a-Service (multi-tenant) | Existing alumni platforms are paid, closed, and built for big universities; small communities have nothing |
| Name | **Nestwork** (nest + network) | "Alumnest" was rejected: an alumni platform with that name already exists |
| Team | Solo | — |
| Backend | **Flask + flask-smorest** (REST) | A direct evolution of the semester code; Swagger/OpenAPI generated automatically |
| Database | **PostgreSQL** (Neon, free) | The data is highly relational: users ↔ communities ↔ mentorships |
| Login (factor 1) | **Google OAuth 2.0 + OpenID Connect** | Easiest setup; demonstrates the full Chapter 3 flow (code → access token + ID token) |
| 2FA (factor 2) | **TOTP authenticator app** + backup codes | A real "something you have" factor; based on HMAC (Chapter 3); no external service |
| Mentor matching | **Transparent score** (no AI) | Explainable line by line in Q&A; AI matching moves to a later release |
| MCP / agentic AI | **Not in R0** — roadmap only | — |
| Hosting | **Render** (backend, Docker) + **Neon** (DB) + **Vercel** (frontend) — no credit card | Verified free tiers; Render's own free DB expires, so we avoid it |
| Language | English | — |

---

## 1. Motivation (the story)

1. **The problem.** When people leave a club, a bootcamp or a volunteering program, the connection dies. All that's left is a silent WhatsApp group. Their experience, job leads and mentoring potential are lost.
2. **The current market.** Alumni platforms exist (Hivebrite, Graduway/Gravyty, Almabase, PeopleGrove…), but they are **paid SaaS products built for universities and companies**. None offers a free, open API that a 30-person club can plug into.
3. **LinkedIn doesn't solve it.** LinkedIn groups are generic, and LinkedIn's API keeps profile and career data for paid partners only.
4. **Our answer.** Nestwork is an **API first**. Any community can create its own space, grow it through invitations and vouching, and connect its own website or tools to it.

**The three consumers of the API** (the answer to "why an API and not just a website?"):
1. The Nestwork web app (our frontend)
2. Communities' own websites and tools, through **API keys** and **webhooks**
3. Any future client: mobile apps, partner platforms, AI assistants (later releases)

**"The API collects the DB"** (the professor's remark): there is no pre-loaded dataset. Communities and their alumni create every row through the API. This is the read-write Web 2.0 idea from Chapter 1.

---

## 2. Scope of Release 0

### In scope
| Module | What it does |
|---|---|
| **Auth & security** | Google sign-in (OIDC), our own JWT access and refresh tokens, TOTP 2FA with backup codes, roles |
| **Communities** | Create and manage a community (club, bootcamp, school, NGO, program…), public or private, logo, description |
| **Membership & trust** | Join with an invite code, or request to join and get **vouched for by 2 verified members** (or approved by an admin); roles: owner / admin / member |
| **Cohorts** | "Class of 2022", "Bootcamp Spring 2024"… |
| **Profiles** | Headline, city, industry, skills, "open to mentor" flag, **career timeline** (experiences) — "where are they now" |
| **Directory** | Search members by cohort, skill, city, industry or name, with pagination |
| **Mentorship** | Mentor suggestions with a **transparent match score**; request → accept/decline → complete |
| **Opportunities** | A jobs/internships/freelance board posted by alumni, with optional referral |
| **Events** | Create events, RSVP, **export to calendar (.ics)** |
| **Alumni map & stats** | Members geocoded by city (OpenStreetMap), a world map, community statistics |
| **Developer platform** | Per-community API keys (with rate limits), **HMAC-signed webhooks** |
| **REST maturity extras** | JSON **and XML** (content negotiation), **HATEOAS links**, pagination, consistent errors, versioned URLs |

### Out of scope for R0 (goes to the roadmap)
Messaging/chat, notifications, LinkedIn import, AI matching, mobile app, donations, white-label branding, MCP/AI-agent access, recruiter marketplace.

### Optional — cut first if we run short
Webhooks → alumni map → events.

---

## 3. Roles & permissions

| Action | Visitor | Pending member | Member | Admin | Owner |
|---|---|---|---|---|---|
| See public community info | ✅ | ✅ | ✅ | ✅ | ✅ |
| See members directory / opportunities / events | ❌ | ❌ | ✅ | ✅ | ✅ |
| Vouch for a pending member | ❌ | ❌ | ✅ | ✅ | ✅ |
| Post opportunities / request mentorship / RSVP | ❌ | ❌ | ✅ | ✅ | ✅ |
| Create events, invitations, cohorts | ❌ | ❌ | ❌ | ✅ | ✅ |
| Approve / suspend members, change roles | ❌ | ❌ | ❌ | ✅ | ✅ |
| Manage API keys & webhooks | ❌ | ❌ | ❌ | ✅ | ✅ |
| Delete community / transfer ownership | ❌ | ❌ | ❌ | ❌ | ✅ |

Users are **global** (one account), and their roles live **per community** on the Membership. The same person can be an owner in one community and a regular member in another.

---

## 4. Domain model (draft class diagram)

```mermaid
classDiagram
    class User {
      id
      email
      full_name
      avatar_url
      headline
      city
      latitude
      longitude
      industry
      open_to_mentor
      totp_secret (encrypted)
      two_factor_enabled
      created_at
    }
    class OAuthIdentity {
      provider
      subject
    }
    class BackupCode {
      code_hash
      used_at
    }
    class Community {
      id
      slug
      name
      type
      description
      logo_url
      visibility
      created_at
    }
    class Membership {
      role
      status
      joined_at
    }
    class Cohort {
      label
      year
    }
    class Invitation {
      code
      max_uses
      uses
      expires_at
    }
    class Vouch {
      created_at
    }
    class Experience {
      title
      organization
      city
      start_date
      end_date
    }
    class Skill {
      name
    }
    class Mentorship {
      topic
      status
      match_score
      created_at
    }
    class Opportunity {
      type
      title
      company
      city
      remote
      apply_url
      deadline
    }
    class Event {
      title
      starts_at
      ends_at
      location
      online_url
    }
    class RSVP {
      status
    }
    class ApiKey {
      prefix
      key_hash
      scopes
      last_used_at
    }
    class Webhook {
      url
      secret
      events
      active
    }

    User "1" --> "*" OAuthIdentity
    User "1" --> "*" BackupCode
    User "1" --> "*" Experience
    User "*" --> "*" Skill : has
    User "*" --> "*" Skill : wants to learn
    User "1" --> "*" Membership
    Community "1" --> "*" Membership
    Community "1" --> "*" Cohort
    Cohort "1" --> "*" Membership
    Community "1" --> "*" Invitation
    Membership "1" --> "*" Vouch : gives
    Membership "1" --> "*" Vouch : receives
    Community "1" --> "*" Mentorship
    User "1" --> "*" Mentorship : mentor
    User "1" --> "*" Mentorship : mentee
    Community "1" --> "*" Opportunity
    User "1" --> "*" Opportunity : posts
    Community "1" --> "*" Event
    Event "1" --> "*" RSVP
    User "1" --> "*" RSVP
    Community "1" --> "*" ApiKey
    Community "1" --> "*" Webhook
```

**The evolution story for the presentation:** week 1 we had `Student 1—N Report`. Release 0 has `User N—N Community through Membership`. The classroom diagram grew into a multi-tenant one.

**Multi-tenancy choice:** one shared database, where every community-owned row carries a `community_id`. The alternative, one schema or database per community, is overkill and impossible on free hosting. Shared rows are the standard SaaS approach.

---

## 5. API design

### Conventions (each one maps to a course concept)
| Convention | Example | Course link |
|---|---|---|
| Resource URIs, nouns only, versioned | `/api/v1/communities/insat-robotics/members` | Ch2: addressability, uniform interface |
| Correct verbs & status codes | `POST` → 201, `DELETE` → 204, validation → 422, no rights → 403 | Ch1: HTTP, Ch2: idempotency |
| Stateless | Every request carries `Authorization: Bearer <JWT>` | Ch2: communicate statelessly |
| Content negotiation | `Accept: application/xml` → XML, otherwise JSON | Ch1: XML/JSON, Ch2: representation oriented |
| HATEOAS | Every resource returns `_links` (self, members, join…) | Ch2: hypermedia as the engine of application state |
| Pagination & filters | `?page=2&per_page=20&skill=python&city=Tunis` | — |
| Consistent errors | `{"code": 403, "status": "Forbidden", "message": "..."}` | — |
| Rate limiting | Free tier: 100 req/hour per API key → `429 Too Many Requests` | Ch1: "managed and measured"; business model |

### Endpoints (about 50, all under `/api/v1`)

**Auth & account**
| Method | Path | Purpose |
|---|---|---|
| GET | `/auth/google/login` | Redirect to Google (authorization code request, with `state`) |
| GET | `/auth/google/callback` | Google sends back the code → we exchange it for tokens and verify the ID token |
| POST | `/auth/exchange` | Frontend trades a one-time ticket for tokens (or gets "2FA required") |
| POST | `/auth/2fa/setup` | Generate a TOTP secret + QR code |
| POST | `/auth/2fa/enable` | Confirm the first code → 2FA on, return backup codes |
| POST | `/auth/2fa/verify` | Second step of login: TOTP or backup code → access + refresh tokens |
| POST | `/auth/2fa/disable` | Turn off 2FA (requires a current code) |
| POST | `/auth/refresh` | New access token from a refresh token |
| POST | `/auth/logout` | Revoke the refresh token |
| GET / PATCH | `/me` | My profile |
| GET / POST | `/me/experiences` | My career timeline |
| PATCH / DELETE | `/me/experiences/{id}` | |
| PUT | `/me/skills` | My skills and "wants to learn" skills |
| GET | `/me/communities` | Communities I belong to |
| GET | `/me/mentorships` | My mentorships (as mentor and as mentee) |
| GET | `/users/{id}` | Public profile (only what the viewer may see) |

**Communities, cohorts, members**
| Method | Path | Purpose |
|---|---|---|
| GET / POST | `/communities` | Browse public communities / create one (creator becomes owner) |
| GET / PATCH / DELETE | `/communities/{slug}` | |
| GET / POST | `/communities/{slug}/cohorts` | |
| PATCH / DELETE | `/communities/{slug}/cohorts/{id}` | |
| POST | `/communities/{slug}/join` | Join with an invite code (→ verified) or without one (→ pending) |
| GET | `/communities/{slug}/members` | Directory with filters and pagination |
| GET / PATCH / DELETE | `/communities/{slug}/members/{user_id}` | View / change role or status / remove |
| POST | `/communities/{slug}/members/{user_id}/vouch` | Vouch for a pending member (2 vouches → verified) |
| GET / POST | `/communities/{slug}/invitations` | |
| DELETE | `/communities/{slug}/invitations/{id}` | |
| GET | `/communities/{slug}/stats` | Members per cohort, top skills, top cities, industries |
| GET | `/communities/{slug}/map` | Member locations (city level) for the world map |

**Mentorship**
| Method | Path | Purpose |
|---|---|---|
| GET | `/communities/{slug}/mentors` | Mentors ranked by match score for me, **with the score breakdown** |
| POST | `/communities/{slug}/mentorships` | Request a mentor |
| PATCH | `/mentorships/{id}` | Accept / decline / complete |

**Opportunities**
| Method | Path | Purpose |
|---|---|---|
| GET / POST | `/communities/{slug}/opportunities` | List (filter by type, city, remote) / post |
| GET / PATCH / DELETE | `/opportunities/{id}` | |

**Events**
| Method | Path | Purpose |
|---|---|---|
| GET / POST | `/communities/{slug}/events` | |
| GET / PATCH / DELETE | `/events/{id}` | |
| PUT / DELETE | `/events/{id}/rsvp` | RSVP (PUT is idempotent — a good Ch2 example) |
| GET | `/events/{id}/calendar.ics` | Add to Google Calendar, Outlook, Apple Calendar |

**Developer platform**
| Method | Path | Purpose |
|---|---|---|
| GET / POST | `/communities/{slug}/api-keys` | The key is shown **once**; only its hash is stored |
| DELETE | `/communities/{slug}/api-keys/{id}` | Revoke |
| GET / POST | `/communities/{slug}/webhooks` | Subscribe to `member.verified`, `opportunity.created`, `event.created` |
| DELETE | `/communities/{slug}/webhooks/{id}` | |
| POST | `/communities/{slug}/webhooks/{id}/test` | Send a signed test event |
| GET | `/public/communities/{slug}/opportunities` | For a club's website, with `X-API-Key` |
| GET | `/public/communities/{slug}/events` | Same |

**Meta:** `GET /health`, Swagger UI at `/swagger-ui`, OpenAPI spec at `/openapi.json`.

---

## 6. Security design

### Login flow (OAuth 2.0 authorization code + OIDC + TOTP)
```
Browser            Nestwork Frontend        Nestwork API                 Google
  | click "Sign in with Google"  |                |                         |
  |------------------------------>| GET /auth/google/login ---------------->|
  |<----------------------------- 302 redirect to Google (client_id, redirect_uri, scope=openid email profile, state)
  |----------------------- user logs in at Google, consents ------------->|
  |<--------- 302 back to /auth/google/callback?code=...&state=... --------|
  |                               |  API checks state, POSTs code + client_secret to Google
  |                               |  ← access token + ID token (JWT); API verifies ID token signature & audience
  |                               |  finds/creates the User → issues a one-time ticket
  |<-- redirect to frontend /auth/callback?ticket=... ---|
  |                               | POST /auth/exchange {ticket}
  |                               |   2FA off → access + refresh tokens
  |                               |   2FA on  → "2FA required" + short-lived temp token
  |  user types the 6-digit code  | POST /auth/2fa/verify {temp_token, code}
  |                               |   ← access token (15 min) + refresh token (7 days)
```
- **Factor 1** — something you **know**: the Google password, checked by Google.
- **Factor 2** — something you **have**: the phone with the authenticator app.
- Google's tokens are used **only once** to identify the user. Our API then issues **its own** JWTs, so Google never touches the rest of our API.

### Tokens
| Token | Lifetime | Where | Notes |
|---|---|---|---|
| Access token (JWT, HS256) | 15 min | Sent as `Authorization: Bearer` | Contains `sub` (user id) only — permissions are checked per community in the database |
| Refresh token | 7 days | Stored hashed in the DB, can be revoked | Rotated on every refresh; logout revokes it |

### TOTP (RFC 6238)
- Enrollment: the server creates a random secret → shows a QR code (`otpauth://…`) → the user scans it → confirms with one code.
- Verification: `code = HMAC-SHA1(secret, floor(time / 30))` truncated to 6 digits; we accept ±1 time step for clock drift.
- The secret is **encrypted at rest**; 8 **single-use backup codes** are stored **hashed**.
- Brute-force protection: rate limit on `/auth/2fa/verify`.

### Other protections
- **API keys:** random, shown once, stored as a SHA-256 hash, scoped to one community, rate limited.
- **Webhooks:** each request carries `X-Nestwork-Signature: sha256=HMAC(secret, timestamp + "." + body)` and a timestamp. The receiver recomputes it, which proves the message came from us and wasn't altered — exactly the HMAC slide of Chapter 3.
- Input validation on every endpoint (Marshmallow), CORS restricted to our frontend's domain, HTTPS everywhere (Render and Vercel provide it), secrets in environment variables, never in Git.
- Privacy: the map shows **city-level** locations only, never exact addresses.

---

## 7. Mentor match score (transparent, no AI)

For a mentee M and a candidate mentor T in the same community:

| Criterion | Weight | Rule |
|---|---|---|
| Skill fit | 50 | Overlap between M's "wants to learn" skills and T's skills (Jaccard similarity × 50) |
| Same industry | 20 | 20 if equal, else 0 |
| Same city | 15 | 15 if equal, else 0 |
| Shared cohort or a close cohort year | 15 | 15 for the same cohort, 8 for ±2 years |

Only members with `open_to_mentor = true` are candidates. The response shows the breakdown, e.g. `"score": 82, "why": ["3 of 4 skills you want", "same industry", "same city"]`. That explainability is a feature in itself, and it's a ready-made Q&A answer.

---

## 8. External APIs and services (the "mashup")

| Service | Used for | Cost / limits |
|---|---|---|
| **Google OAuth 2.0 / OpenID Connect** | Sign-in | Free; scopes `openid email profile` need no Google verification review |
| **OpenStreetMap Nominatim** | City → coordinates for the map | Free; 1 request per second max, so we geocode once when a profile changes and store the result |
| **Leaflet + OpenStreetMap tiles** | The world map on the frontend | Free |
| **iCalendar (.ics) standard** | Event export to any calendar app | No API needed — it's an open format |
| (optional) **GitHub REST API** | Show public repos on tech profiles | Free, 60 requests/hour unauthenticated |

---

## 9. Tech stack & architecture

```
 ┌────────────────────────┐        HTTPS/JSON         ┌───────────────────────────────┐        ┌──────────────┐
 │  Frontend (Vercel)     │ ───────────────────────▶  │  Nestwork API (Render, Docker)│ ─────▶ │ PostgreSQL   │
 │  React + Vite +        │                           │  Flask + flask-smorest        │        │ (Neon)       │
 │  Tailwind + Leaflet    │ ◀───────────────────────  │  SQLAlchemy + Alembic         │        └──────────────┘
 └────────────────────────┘                           │  Authlib, flask-jwt-extended, │
           ▲                                          │  pyotp, flask-limiter         │ ─────▶ Google OIDC
           │  X-API-Key                               └───────────────────────────────┘ ─────▶ Nominatim
 ┌────────────────────────┐                                         │ HMAC-signed POST
 │ A club's own website   │                                         ▼
 └────────────────────────┘                               Community webhook receivers
```

| Layer | Choice |
|---|---|
| Language | Python 3.12 |
| Framework | Flask + **flask-smorest** (blueprints, MethodViews, Marshmallow, Swagger) — the course stack |
| ORM & migrations | Flask-SQLAlchemy + **Flask-Migrate (Alembic)** — replaces `db.create_all()` |
| Auth | **Authlib** (Google OIDC client), **flask-jwt-extended**, **pyotp** + **qrcode**, cryptography (to encrypt TOTP secrets) |
| Extras | flask-limiter (rate limiting), flask-cors, dicttoxml (XML output), gunicorn (production server) |
| Database | PostgreSQL 16 — locally in Docker Compose, Neon in production |
| Tests | pytest + a test database; GitHub Actions runs the tests on every push |
| Frontend | React + Vite + Tailwind CSS + Leaflet |
| API testing | Swagger UI + an **Insomnia** collection exported into the repo |

### Repository layout (one public GitHub repo: `nestwork`)
```
nestwork/
├── backend/
│   ├── app.py, config.py, db.py, extensions.py
│   ├── models/        (user, community, membership, ...)
│   ├── schemas/       (Marshmallow)
│   ├── resources/     (one blueprint per module)
│   ├── services/      (matching, geocoding, webhooks, totp, tokens)
│   ├── migrations/
│   ├── seed.py        (demo communities)
│   ├── tests/
│   ├── Dockerfile, requirements.txt
├── frontend/          (React app)
├── docs/              (class diagram, architecture, Insomnia collection, screenshots)
├── docker-compose.yml (API + Postgres for local development)
├── .github/workflows/ci.yml
└── README.md
```

**Git history as evidence:** the **first commit is the classroom code**, unchanged, tagged `classroom-baseline`. Every later commit shows what was added on top. The professor can literally see the 50 g → 3 kg.

**Classroom bugs to fix and mention:** `StudentSchema.items` should have been `reports`; `PUT /report/<id>` crashed when it created a report without `student_id`.

---

## 10. Frontend (creative direction)

- **Style:** warm, friendly and youthful — a "nest" palette (warm amber + deep green), rounded cards, playful illustrations. It should not look like an admin template.
- **Pages:**
  1. **Landing:** the pitch, the "three consumers", a "Create your community's Nestwork" button
  2. **Sign in → 2FA setup** (QR code) **→ 2FA verify**
  3. **My dashboard:** my communities, my mentorships, upcoming events
  4. **Community space** (tabs): Members directory · Map · Mentors · Opportunities · Events · Stats
  5. **Profile:** career timeline, skills, open-to-mentor switch
  6. **Admin panel:** invitations, pending members and vouches, cohorts, roles
  7. **Developer panel:** API keys, webhooks with a "send test" button, link to Swagger

---

## 11. Demo data (seed script)

| Community | Type | Purpose in the demo |
|---|---|---|
| INSAT Robotics Club Alumni | University club | Tech skills, mentors |
| TBS Business Analytics Club Alumni | University club | Business and data profiles, opportunities |
| Tunis Code Bootcamp — all cohorts | Bootcamp | Several cohorts |
| Green Volunteers Tunisia | NGO | Events |
| Lycée Pilote Ariana — Class of 2021 | High-school class | A small private community |

About 40 fictional members spread across Tunis, Paris, Montreal, Berlin, Dubai and other cities, so the map looks alive. **You** belong to two communities, which shows "one account, many memberships" live. The demo data is clearly labelled as fictional.

---

## 12. Timeline

| Dates | Phase | Output |
|---|---|---|
| **Dec 16–19** | Setup | Accounts ready (see §15), repo with the classroom baseline, Docker Compose + Postgres, project structure, **first deployment of a "hello" API to Render + Neon** (we de-risk hosting on day 1) |
| **Dec 20–24** | Security core | Google OIDC, JWT access/refresh, TOTP + backup codes, roles — tested and deployed |
| **Dec 25–31** | Core domain | Communities, cohorts, membership, invitations, vouching, profiles, experiences, directory, mentorship + score, opportunities, events + .ics |
| **Jan 1–4** | REST extras & developer platform | XML negotiation, HATEOAS, pagination, rate limits, API keys, webhooks, geocoding + map/stats endpoints, seed data, tests + CI |
| **Jan 5–9** | Frontend | All pages, deployed on Vercel, connected to the live API |
| **Jan 9–11** | Documentation | README, Swagger descriptions, Insomnia collection, final class diagram |
| **Jan 10–13** | Report | LaTeX on Overleaf (≤ 10 pages) |
| **Jan 12–14** | Presentation & video | Slides + speech script, 5-minute screen recording, AI log export, final checks |
| **Jan 15** | **Submission** | — |

At the end of each phase I'll give you a short **"how it works + likely questions"** brief, so you understand everything as it's built rather than all at the end.

---

## 13. Deliverables checklist

- [ ] Class diagram (final, as an image + in the report)
- [ ] Backend API — live URL
- [ ] Frontend — live URL
- [ ] OAuth 2.0 (Google OIDC) + TOTP 2FA
- [ ] GitHub repo, clear README, documentation (Swagger + Insomnia + docs/)
- [ ] LaTeX report, ≤ 10 pages, cover page, sections only, **features comparison table**, conclusion with releases 1–4
- [ ] Presentation, 5–7 min (slides 30% / speech 70%), general → specific, business & marketing
- [ ] 5-minute screen recording (features, endpoints in Insomnia and frontend; no code)
- [ ] AI conversation log (this conversation included)
- [ ] Submit by **January 15**

### Report outline (≤ 10 pages)
Cover page → Abstract → 1 Motivation → 2 State of the art (ProgrammableWeb retired in 2023; checked RapidAPI Hub, Postman API Network, APIs.guru, public-apis; competitor review + **features table**) → 3 Scope → 4 Model (class diagram, multi-tenancy) → 5 Architecture & technology choices (why PostgreSQL, why Flask-smorest) → 6 API design (REST principles, endpoint overview, XML/JSON, HATEOAS) → 7 Security (OAuth/OIDC flow, JWT, TOTP, API keys, HMAC) → 8 Deployment → 9 Business model → 10 Conclusion & future releases.

### Presentation flow (~6 min)
Problem & motivation (45 s) → Does it already exist? + comparison table (45 s) → The idea & the three consumers (30 s) → Model & database choice (45 s) → API design & REST principles (45 s) → Security (60 s) → Live demo highlights (60 s) → Business model & roadmap R1–R4 (30 s) → AI tools used & why (15 s).

### Features comparison table (to research properly before the report)
Columns: open public API · free for small communities · multi-community account · trust/vouching · mentor matching · webhooks · XML + JSON · self-serve setup.
Rows: Nestwork · Hivebrite · Graduway/Gravyty · Almabase · PeopleGrove · LinkedIn Groups · Discord/WhatsApp communities.

---

## 14. Roadmap & business model

| Release | Content |
|---|---|
| **R0 (now)** | Everything in §2 |
| R1 | Messaging, notifications (email/push), LinkedIn profile import, more sign-in providers |
| R2 | AI mentor matching, analytics dashboard for admins (**paid tier**), white-label branding |
| R3 | Mobile app, fundraising & donations, MCP/AI-assistant access ("find me a mentor in data science") |
| R4 | Cross-community talent marketplace for recruiters (**B2B revenue**), "Sign in with Nestwork" as an OAuth provider |

**Business model (freemium, API economy):**
- **Free:** up to 200 members, 100 API requests per hour.
- **Pro (per community, monthly):** analytics, white-label, higher API limits, more webhooks.
- **Later:** paid recruiter access to opted-in talent across communities, and sponsored opportunity posts.

---

## 15. What I need from you before execution

Account creation is yours to do (I can't create accounts for you):
1. **GitHub** account (for the public repo)
2. **Google Cloud** account → we'll create the OAuth client together (free, no card for this)
3. **Render** account (sign up with GitHub)
4. **Neon** account (sign up with GitHub)
5. **Vercel** account (sign up with GitHub)
6. **Overleaf** account (for the report)
7. **Insomnia** installed, plus an **authenticator app** on your phone (Google Authenticator or Microsoft Authenticator)
8. Locally: **Docker Desktop**, **Python 3.12**, **Node.js LTS**, **Git** — I'll check what's already installed

---

## 16. Risks & how we handle them

| Risk | Mitigation |
|---|---|
| Render's cold start (~1 min) during the live demo | Open the site 2 minutes before; optional free pinger every 10 minutes |
| Too much scope for one person in 4 weeks | A clear cut order (webhooks → map → events); deploy early and often |
| Google OAuth setup mistakes (redirect URIs) | Set it up on day 1–2, test both local and production URLs |
| Neon pauses after 5 minutes idle | It wakes in under a second; no action needed |
| Hard Q&A | A "how it works + likely questions" brief after each phase; you review every phase |
| Losing the AI log | Export this conversation at the end; keep everything in one session where possible |

---

## 17. Likely Q&A questions (we'll prepare answers together)

1. Does this API already exist? How did you check, given that ProgrammableWeb is closed?
2. Why an API and not just a website?
3. Why PostgreSQL and not MongoDB?
4. Explain the OAuth 2.0 authorization code flow step by step. What is the `state` parameter for?
5. What's the difference between an access token, an ID token and a refresh token?
6. Why do you issue your own JWT instead of using Google's token everywhere?
7. How does TOTP work without the phone being connected to the internet?
8. What happens if a user loses their phone?
9. Where is your API stateless? Isn't storing refresh tokens "state"?
10. Show me a HATEOAS response. Why does it matter?
11. Why PUT for RSVP and POST for creating an opportunity? (idempotency)
12. How do you keep one community from seeing another community's data?
13. How does a webhook receiver know the message really came from you?
14. What did you add compared to the course material?
15. How would this make money?
