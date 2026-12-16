import json
import os

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, request
from flask_smorest import Api
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

load_dotenv()

import models  # noqa: E402,F401  (registers the tables with SQLAlchemy)
from config import Config  # noqa: E402
from extensions import cors, db, jwt, limiter, migrate  # noqa: E402


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    # Behind Vercel/Render's proxy: trust one hop of X-Forwarded-* so url_for(_external=True) builds the https
    # Google redirect URI and the rate limiter sees the client's IP, not the proxy's.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    if not app.config.get("TESTING") and app.config["SECRET_KEY"].startswith("dev-") and os.getenv("FLASK_ENV") == "production":
        raise RuntimeError("Set SECRET_KEY in production.")

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)
    cors.init_app(app, origins=app.config["CORS_ORIGINS"], supports_credentials=False,
                  expose_headers=["X-Pagination"])

    api = Api(app)
    api.spec.components.security_scheme("bearerAuth", {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"})
    api.spec.options["security"] = [{"bearerAuth": []}]
    api.spec.options["info"] = {"description": (
        "Nestwork: an open, multi-tenant REST API that lets any small community run its own alumni network.\n\n"
        "Authenticate with `Authorization: Bearer <access token>` (get one through Google sign-in + optional TOTP 2FA). "
        "Send `Accept: application/xml` to get XML instead of JSON. Responses carry HATEOAS `_links`.")}

    from resources.auth import blp as auth_blp, init_oauth
    from resources.communities import blp as communities_blp, members_blp
    from resources.developer import blp as developer_blp
    from resources.events import blp as events_blp
    from resources.me import blp as me_blp
    from resources.mentorship import blp as mentorship_blp
    from resources.opportunities import blp as opportunities_blp

    init_oauth(app)
    for b in (auth_blp, me_blp, communities_blp, members_blp, mentorship_blp, opportunities_blp, events_blp, developer_blp):
        api.register_blueprint(b)

    register_jwt_errors()
    register_error_handlers(app)
    register_xml_negotiation(app)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "nestwork-api", "version": "v1"}

    @app.get("/")
    def index():
        return {"name": "Nestwork API", "docs": "/swagger-ui", "openapi": "/openapi.json", "health": "/health",
                "_links": {"communities": {"href": "/api/v1/communities", "method": "GET"}}}

    @app.cli.command("seed")
    def seed_cmd():
        """Fill the database with the fictional demo communities."""
        from seed import run
        run()

    return app


def register_jwt_errors():
    def err(code, status, message):
        return jsonify({"code": code, "status": status, "message": message}), code

    jwt.unauthorized_loader(lambda reason: err(401, "Unauthorized", "Missing or malformed Authorization header."))
    jwt.invalid_token_loader(lambda reason: err(401, "Unauthorized", "Invalid token."))
    jwt.expired_token_loader(lambda h, p: err(401, "Unauthorized", "Token expired. Use /auth/refresh."))


def register_error_handlers(app):
    @app.errorhandler(404)
    @app.errorhandler(405)
    @app.errorhandler(429)
    def http_error(e):
        msg = {429: "Rate limit exceeded. Slow down and retry later."}.get(e.code, e.description)
        return jsonify({"code": e.code, "status": e.name, "message": msg}), e.code

    @app.errorhandler(Exception)
    def unexpected(e):
        if isinstance(e, HTTPException):
            return e
        app.logger.exception("unhandled error")
        return jsonify({"code": 500, "status": "Internal Server Error", "message": "Unexpected server error."}), 500


def register_xml_negotiation(app):
    """Content negotiation (Chapter 1: XML and JSON): `Accept: application/xml` turns any JSON answer into XML."""
    from dicttoxml import dicttoxml

    @app.after_request
    def to_xml(resp):
        if (request.path.startswith("/api/") and resp.mimetype == "application/json"
                and request.accept_mimetypes.best_match(["application/json", "application/xml"]) == "application/xml"
                and request.accept_mimetypes["application/xml"] > request.accept_mimetypes["application/json"]):
            data = json.loads(resp.get_data(as_text=True) or "null")
            xml = dicttoxml(data, custom_root="response", attr_type=False)
            return Response(xml, status=resp.status_code, mimetype="application/xml",
                            headers={k: v for k, v in resp.headers if k.lower() not in ("content-type", "content-length")})
        return resp


app = create_app() if os.getenv("NESTWORK_NO_AUTOAPP") != "1" else None
