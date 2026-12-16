import os
import re


def _db_url(url: str) -> str:
    """Accept any Postgres URL flavour (postgres://, postgresql+psycopg://, ...) and pin the installed psycopg2 driver
    (SQLAlchemy 2.1 made psycopg 3 the default for plain postgresql:// URLs)."""
    return re.sub(r"^postgres(ql)?(\+\w+)?://", "postgresql+psycopg2://", url.strip().strip("'\""))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", os.getenv("SECRET_KEY", "dev-jwt-secret-change-me-32bytes-min"))
    SQLALCHEMY_DATABASE_URI = _db_url(os.getenv("DATABASE_URL", "sqlite:///data.db"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    PROPAGATE_EXCEPTIONS = True

    # OpenAPI / Swagger
    API_TITLE = "Nestwork API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_JSON_PATH = "openapi.json"
    OPENAPI_SWAGGER_UI_PATH = "/swagger-ui"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"

    # Tokens
    JWT_ACCESS_TOKEN_EXPIRES = 15 * 60          # 15 minutes
    REFRESH_TOKEN_DAYS = 7
    TWO_FA_TOKEN_SECONDS = 5 * 60
    TICKET_SECONDS = 120

    # Google OAuth 2.0 / OpenID Connect
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    CORS_ORIGINS = [o for o in os.getenv("CORS_ORIGINS", os.getenv("FRONTEND_URL", "http://localhost:5173")).split(",") if o]

    # Features
    ENABLE_DEV_LOGIN = os.getenv("ENABLE_DEV_LOGIN", "0") == "1"   # demo/testing only, never in production
    # When set (e.g. "nestwork.test"), dev-login only accepts the fictional demo accounts of that domain,
    # so the live demo can offer one-click login without letting anyone impersonate a real e-mail.
    DEV_LOGIN_DOMAIN = os.getenv("DEV_LOGIN_DOMAIN", "").strip().lower()
    GEOCODING_ENABLED = os.getenv("GEOCODING_ENABLED", "1") == "1"
    WEBHOOKS_ASYNC = os.getenv("WEBHOOKS_ASYNC", "1") == "1"   # set 0 on serverless hosts (no background threads)
    RATELIMIT_ENABLED = True
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    PUBLIC_API_LIMIT = os.getenv("PUBLIC_API_LIMIT", "100 per hour")
    TWO_FA_LIMIT = os.getenv("TWO_FA_LIMIT", "10 per minute")


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    ENABLE_DEV_LOGIN = True
    GEOCODING_ENABLED = False
    WEBHOOKS_ASYNC = False
    RATELIMIT_ENABLED = False
