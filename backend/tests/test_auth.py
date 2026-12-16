import pytest


def test_dev_login_and_me(login):
    s = login("a@x.com")
    r = s.get("/api/v1/me")
    assert r.status_code == 200 and r.get_json()["email"] == "a@x.com"


def test_missing_token_is_401_with_consistent_error(client):
    r = client.get("/api/v1/me")
    assert r.status_code == 401
    assert set(r.get_json()) >= {"code", "status", "message"}


def test_ticket_is_single_use(client):
    t = client.post("/api/v1/auth/dev-login", json={"email": "t@x.com"}).get_json()["ticket"]
    assert client.post("/api/v1/auth/exchange", json={"ticket": t}).status_code == 200
    assert client.post("/api/v1/auth/exchange", json={"ticket": t}).status_code == 401


def test_dev_login_domain_restriction(app, client):
    app.config["DEV_LOGIN_DOMAIN"] = "nestwork.test"
    assert client.post("/api/v1/auth/dev-login", json={"email": "victim@gmail.com"}).status_code == 403
    assert client.post("/api/v1/auth/dev-login", json={"email": "demo@nestwork.test"}).status_code == 200
    assert client.post("/api/v1/auth/dev-login", json={"email": "a@demo.nestwork.test"}).status_code == 200
    assert client.post("/api/v1/auth/dev-login", json={"email": "x@evilnestwork.test"}).status_code == 403


def test_google_redirect_uri_uses_forwarded_https(app):
    """Behind Vercel's proxy the Google redirect URI must be the public https address."""
    from flask import url_for

    @app.route("/_redirect_uri")
    def _redirect_uri():
        return url_for("auth.GoogleCallback", _external=True)

    r = app.test_client().get("/_redirect_uri", base_url="http://internal:8000",
                              headers={"X-Forwarded-Proto": "https", "X-Forwarded-Host": "nestwork-api.vercel.app"})
    assert r.get_data(as_text=True) == "https://nestwork-api.vercel.app/api/v1/auth/google/callback"


def test_refresh_rotates_and_logout_revokes(client, login):
    s = login("r@x.com")
    old = s.tokens["refresh_token"]
    new = client.post("/api/v1/auth/refresh", json={"refresh_token": old}).get_json()
    assert new["access_token"] and new["refresh_token"] != old
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": old}).status_code == 401   # rotated
    assert client.post("/api/v1/auth/logout", json={"refresh_token": new["refresh_token"]}).status_code == 204
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": new["refresh_token"]}).status_code == 401


def test_full_two_factor_flow(client, login, totp_code):
    s = login("2fa@x.com")
    setup = s.post("/api/v1/auth/2fa/setup").get_json()
    assert setup["otpauth_uri"].startswith("otpauth://totp/") and setup["qr_code"].startswith("data:image/png")
    assert s.post("/api/v1/auth/2fa/enable", json={"code": "000000"}).status_code == 400
    en = s.post("/api/v1/auth/2fa/enable", json={"code": totp_code("2fa@x.com")}).get_json()
    assert len(en["backup_codes"]) == 8

    # next login: factor 1 only gives a challenge, no tokens
    t = client.post("/api/v1/auth/dev-login", json={"email": "2fa@x.com"}).get_json()["ticket"]
    ch = client.post("/api/v1/auth/exchange", json={"ticket": t}).get_json()
    assert ch["two_factor_required"] and "access_token" not in ch
    # the temp token must NOT work as an access token
    r = client.get("/api/v1/me", headers={"Authorization": f"Bearer {ch['temp_token']}"})
    assert r.status_code == 401
    assert client.post("/api/v1/auth/2fa/verify", json={"temp_token": ch["temp_token"], "code": "123456"}).status_code == 401
    ok = client.post("/api/v1/auth/2fa/verify", json={"temp_token": ch["temp_token"], "code": totp_code("2fa@x.com")})
    assert ok.status_code == 200 and ok.get_json()["access_token"]

    # backup code works once only
    code = en["backup_codes"][0]
    assert client.post("/api/v1/auth/2fa/verify", json={"temp_token": ch["temp_token"], "code": code}).status_code == 200
    assert client.post("/api/v1/auth/2fa/verify", json={"temp_token": ch["temp_token"], "code": code}).status_code == 401


def test_totp_secret_encrypted_at_rest(login, app):
    s = login("enc@x.com")
    secret = s.post("/api/v1/auth/2fa/setup").get_json()["secret"]
    from models import User
    stored = User.query.filter_by(email="enc@x.com").first().totp_secret_enc
    assert secret not in stored


def test_2fa_verify_is_rate_limited(app):
    from config import TestConfig
    from app import create_app

    class Limited(TestConfig):
        RATELIMIT_ENABLED = True
        TWO_FA_LIMIT = "3 per minute"
    a = create_app(Limited)
    c = a.test_client()
    codes = [c.post("/api/v1/auth/2fa/verify", json={"temp_token": "x", "code": "1"}).status_code for _ in range(5)]
    assert codes[-1] == 429
