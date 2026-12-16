# Deployment guide (free, no credit card)

Order matters: database → API → Google OAuth → frontend. Total: about 40 minutes.

## 1. Neon (PostgreSQL)
1. neon.tech → sign up with GitHub → create project `nestwork` (region closest to Render).
2. Copy the **connection string** (`postgresql://user:pass@ep-xxx.neon.tech/neondb?sslmode=require`).

## 2. Render (API)
1. Push the repo to GitHub (public repo `nestwork`).
2. render.com → **New + → Blueprint** → select the repo (uses [`render.yaml`](../render.yaml)), or **New → Web Service → Docker**, root `backend`.
3. Environment variables: `DATABASE_URL` (Neon string), `SECRET_KEY` and `JWT_SECRET_KEY` (random), `FRONTEND_URL` and `CORS_ORIGINS` (your Vercel URL, set after step 4), `GOOGLE_CLIENT_ID/SECRET` (step 3).
4. The container runs `flask db upgrade` on every start, then gunicorn. Check `https://<service>.onrender.com/health` and `/swagger-ui`.
5. Seed the demo data once: Render dashboard → service → **Shell** → `flask --app app seed`. (Free plans may lack Shell: run it from your PC instead: `DATABASE_URL=<neon string> flask --app app seed`.)

## 3. Google OAuth client
1. console.cloud.google.com → new project → *OAuth consent screen* (External, add yourself as a test user) → *Credentials → Create OAuth client ID → Web application*.
2. **Authorized redirect URIs**: `https://<service>.onrender.com/api/v1/auth/google/callback` (+ `http://localhost:5001/api/v1/auth/google/callback` for local tests).
3. Paste client id/secret into Render's environment variables. Redeploy.

## 4. Vercel (frontend)
1. vercel.com → import the repo → **Root directory `frontend`**, framework Vite.
2. Environment variable `VITE_API_URL=https://<service>.onrender.com`. (`VITE_DEMO_LOGIN=1` only if you want the demo box on the live site.)
3. Deploy, then put the Vercel URL into Render's `FRONTEND_URL` and `CORS_ORIGINS`.

## 5. Demo day checklist
- Open the API URL **2 minutes before** presenting (Render's free tier sleeps after 15 min idle and takes about a minute to wake up). Optional: a free pinger (UptimeRobot) hitting `/health` every 10 minutes.
- Neon wakes in under a second after idling.
- To demo without Google (e.g. bad Wi-Fi): set `ENABLE_DEV_LOGIN=1` on Render and `VITE_DEMO_LOGIN=1` on Vercel (redeploy), sign in as `demo@nestwork.test`. Switch both back to 0 afterwards.
- Phone with the authenticator app, charged, for the 2FA demo.
