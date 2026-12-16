"""Shared extension objects (created once, bound to the app in app.py)."""
from flask import request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()


def rate_limit_key():
    """Count requests per API key when one is sent, otherwise per IP address."""
    key = request.headers.get("X-API-Key")
    return f"key:{key[:16]}" if key else get_remote_address()


limiter = Limiter(key_func=rate_limit_key, default_limits=[])
