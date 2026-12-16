import os
os.environ["NESTWORK_NO_AUTOAPP"] = "1"

import pyotp
import pytest

from app import create_app
from config import TestConfig
from extensions import db
from services.security import decrypt


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


class Session:
    """A logged-in user helper."""
    def __init__(self, client, email):
        self.client, self.email = client, email
        t = client.post("/api/v1/auth/dev-login", json={"email": email}).get_json()["ticket"]
        self.tokens = client.post("/api/v1/auth/exchange", json={"ticket": t}).get_json()
        self.headers = {"Authorization": f"Bearer {self.tokens['access_token']}"}

    def req(self, method, url, **kw):
        return getattr(self.client, method)(url, headers={**self.headers, **kw.pop("headers", {})}, **kw)

    def get(self, url, **kw): return self.req("get", url, **kw)
    def post(self, url, **kw): return self.req("post", url, **kw)
    def patch(self, url, **kw): return self.req("patch", url, **kw)
    def put(self, url, **kw): return self.req("put", url, **kw)
    def delete(self, url, **kw): return self.req("delete", url, **kw)


@pytest.fixture()
def login(client):
    return lambda email: Session(client, email)


@pytest.fixture()
def totp_code(app):
    def make(email):
        from models import User
        u = User.query.filter_by(email=email).first()
        return pyotp.TOTP(decrypt(u.totp_secret_enc)).now()
    return make
