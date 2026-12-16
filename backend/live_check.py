"""Live smoke test. Usage: python live_check.py [API_URL] [FRONTEND_ORIGIN]
Checks health, JSON/XML, CORS, demo login (and its domain guard), auth, tenancy, mentors and Swagger."""
import sys

import requests

API = (sys.argv[1] if len(sys.argv) > 1 else "https://nestwork-api.vercel.app").rstrip("/")
ORIGIN = sys.argv[2] if len(sys.argv) > 2 else "https://nestwork-xi.vercel.app"
V1 = API + "/api/v1"
ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))


r = requests.get(API + "/health", timeout=60)
check("health 200", r.status_code == 200, r.text[:200])
r = requests.get(V1 + "/communities", timeout=30)
check("public communities list", r.status_code == 200 and r.json().get("items"), r.text[:200])
check("private community hidden from list", all(c["slug"] != "lycee-ariana-2021" for c in r.json().get("items", [])))
r = requests.get(V1 + "/communities", headers={"Accept": "application/xml"}, timeout=30)
check("XML negotiation", r.status_code == 200 and "xml" in r.headers.get("Content-Type", ""), r.headers.get("Content-Type"))
r = requests.options(V1 + "/auth/dev-login", headers={"Origin": ORIGIN, "Access-Control-Request-Method": "POST",
                                                     "Access-Control-Request-Headers": "content-type"}, timeout=30)
check("CORS allows frontend", r.headers.get("Access-Control-Allow-Origin") == ORIGIN, str(r.headers.get("Access-Control-Allow-Origin")))
r = requests.post(V1 + "/auth/dev-login", json={"email": "someone@gmail.com"}, timeout=30)
check("demo login refuses real e-mails", r.status_code in (403, 404), r.status_code)
r = requests.get(V1 + "/me", timeout=30)
check("no token -> 401 with error body", r.status_code == 401 and {"code", "status", "message"} <= set(r.json()))
r = requests.get(V1 + "/communities/lycee-ariana-2021", timeout=30)
check("private community -> 404 for outsiders", r.status_code == 404, r.status_code)

r = requests.post(V1 + "/auth/dev-login", json={"email": "demo@nestwork.test"}, timeout=30)
if r.status_code == 200:
    tok = requests.post(V1 + "/auth/exchange", json={"ticket": r.json()["ticket"]}, timeout=30).json()
    h = {"Authorization": "Bearer " + tok["access_token"]}
    me = requests.get(V1 + "/me", headers=h, timeout=30)
    check("demo login + /me", me.status_code == 200 and me.json()["email"] == "demo@nestwork.test", me.text[:200])
    m = requests.get(V1 + "/communities/insat-robotics/members", headers=h, timeout=30)
    check("members list (paginated)", m.status_code == 200 and m.json().get("items"), m.text[:200])
    p = requests.get(V1 + "/communities/lycee-ariana-2021", headers=h, timeout=30)
    check("private community visible to its member", p.status_code == 200, p.status_code)
    s = requests.get(V1 + "/communities/insat-robotics/mentors", headers=h, timeout=30)
    check("mentor suggestions", s.status_code == 200, s.text[:200])
    evs = requests.get(V1 + "/communities/insat-robotics/events", headers=h, timeout=30).json()["items"]
    ics = requests.get(V1 + f"/events/{evs[0]['id']}/calendar.ics", headers=h, timeout=30)
    check("calendar export", ics.status_code == 200 and "BEGIN:VCALENDAR" in ics.text, ics.status_code)
else:
    check("demo login", False, r.text[:200])

r = requests.get(API + "/swagger-ui", timeout=30)
check("Swagger UI", r.status_code == 200)
r = requests.get(API + "/openapi.json", timeout=30)
check("OpenAPI spec", r.status_code == 200 and len(r.json().get("paths", {})) > 30)
print("\nALL PASSED" if ok else "\nSOME CHECKS FAILED")
sys.exit(0 if ok else 1)
