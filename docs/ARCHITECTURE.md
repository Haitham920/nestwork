# Architecture

```
 Frontend (Vercel)            HTTPS/JSON            Nestwork API (Vercel, Python)            PostgreSQL (Neon)
 React + Vite + Tailwind  ───────────────────▶   Flask + flask-smorest + SQLAlchemy  ───────▶  users, communities, ...
 + Leaflet                ◀───────────────────   Authlib · flask-jwt-extended · pyotp          
        ▲                                         flask-limiter · dicttoxml                ───▶ Google OIDC · Nominatim
        │ X-API-Key                                          │ HMAC-signed POST
 A club's own website                                        ▼
                                                   community webhook receivers
```

## Layers (backend)
| Folder | Role |
|---|---|
| `models/` | SQLAlchemy tables (User, Community, Membership, …) |
| `schemas/` | Marshmallow: input validation and output shape (HATEOAS `_links` included) |
| `resources/` | One blueprint per module: HTTP verbs, status codes, permission checks |
| `services/` | Pure logic: `security` (JWT/TOTP/crypto), `matching`, `geocoding`, `webhooks`, `ics` |
| `utils.py` | `require_member(community, user, role)` is the single multi-tenancy guard |

## Multi-tenancy
One shared database. Every community-owned row has a `community_id`. Roles live on `Membership`, never on `User`, so one person can be owner here and member there. Every endpoint that touches community data calls `require_member`, and `tests/test_communities.py::test_tenant_isolation` proves a member of community A gets 403 on everything of community B. Private communities answer 404 to outsiders (they do not even confirm that they exist).

## Login sequence (OAuth 2.0 code + OIDC + TOTP)
1. `GET /auth/google/login` → 302 to Google (client_id, redirect_uri, scope `openid email profile`, `state`).
2. Google → `GET /auth/google/callback?code&state`. Authlib verifies `state`, posts the code + client secret to Google, receives access token + **ID token**, and validates the ID token's signature and audience.
3. API finds or creates the `User`, stores a **one-time ticket** (hashed, 2 min) and redirects to the frontend `/auth/callback?ticket=…`. Tokens never travel in a URL.
4. `POST /auth/exchange {ticket}`: 2FA off → access + refresh tokens. 2FA on → `two_factor_required` + 5-minute temp token (rejected by every other endpoint).
5. `POST /auth/2fa/verify {temp_token, code}` → TOTP (±1 step) or a backup code → access (15 min) + refresh (7 days, hashed in DB, rotated on use).

Google's tokens are used once, only to identify the user. After that, the API only trusts its own JWTs.

## Statelessness
Every request carries its JWT. The access token holds only `sub`. Permissions are read from the DB per community. Refresh tokens are the only server-side session-like state, by design: that's what makes logout and rotation (revocation) possible.

## Security summary
- TOTP secret: encrypted at rest (Fernet, key derived from `SECRET_KEY`). Backup codes: SHA-256 hashed, single use.
- API keys: `nw_` + 256 random bits, shown once, SHA-256 hashed, scoped to one community, rate limited (100/hour, then 429).
- Webhooks: `X-Nestwork-Signature: sha256=HMAC(secret, timestamp + "." + body)`.
- Rate limit on `/auth/2fa/verify` (brute-force protection). CORS restricted to the frontend origin. Secrets only in environment variables.
- Map shows city-level locations only. Strangers see only name + picture of a user.
- `ENABLE_DEV_LOGIN` (demo/testing) is **off** by default and must stay off in production.
