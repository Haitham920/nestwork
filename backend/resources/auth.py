from authlib.integrations.flask_client import OAuth
from flask import current_app, redirect
from flask.views import MethodView
from flask_jwt_extended import decode_token
from flask_smorest import Blueprint, abort

from extensions import db, limiter
from models import OAuthIdentity, User
from schemas import (DevLoginSchema, ExchangeSchema, RefreshSchema, TokenSchema, TwoFACodeSchema, TwoFAVerifySchema)
from services import security
from utils import auth_required, current_user

blp = Blueprint("auth", __name__, url_prefix="/api/v1/auth", description="Sign-in with Google (OAuth 2.0 + OpenID Connect), JWT tokens and TOTP two-factor authentication")
oauth = OAuth()


def init_oauth(app):
    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=app.config["GOOGLE_CLIENT_ID"],
        client_secret=app.config["GOOGLE_CLIENT_SECRET"],
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


def _login_response(user):
    """Factor 1 passed. If 2FA is on, the client must still prove factor 2."""
    if user.two_factor_enabled:
        return {"two_factor_required": True, "temp_token": security.temp_2fa_token(user)}
    return security.issue_tokens(user)


@blp.route("/google/login")
class GoogleLogin(MethodView):
    @blp.doc(description="Step 1 of the authorization-code flow: redirects the browser to Google (client_id, redirect_uri, scope, state).")
    @blp.response(302)
    def get(self):
        if not current_app.config["GOOGLE_CLIENT_ID"]:
            abort(503, message="Google sign-in is not configured on this server.")
        from flask import url_for
        return oauth.google.authorize_redirect(url_for("auth.GoogleCallback", _external=True))


@blp.route("/google/callback")
class GoogleCallback(MethodView):
    @blp.doc(description="Google redirects here with ?code&state. We check state, exchange the code for tokens, verify the ID token, then hand the frontend a one-time ticket.")
    @blp.response(302)
    def get(self):
        token = oauth.google.authorize_access_token()   # verifies `state`, swaps code for access + ID token, validates ID token signature/audience
        info = token.get("userinfo") or oauth.google.userinfo()
        if not info.get("email") or not info.get("email_verified", True):
            abort(400, message="Google account has no verified email.")
        ident = OAuthIdentity.query.filter_by(provider="google", subject=info["sub"]).first()
        if ident:
            user = ident.user
        else:
            user = User.query.filter_by(email=info["email"].lower()).first()
            if not user:
                user = User(email=info["email"].lower(), full_name=info.get("name") or info["email"].split("@")[0],
                            avatar_url=info.get("picture"))
                db.session.add(user)
                db.session.flush()
            db.session.add(OAuthIdentity(user_id=user.id, provider="google", subject=info["sub"]))
            db.session.commit()
        ticket = security.issue_ticket(user)
        return redirect(f"{current_app.config['FRONTEND_URL']}/auth/callback?ticket={ticket}")


@blp.route("/dev-login")
class DevLogin(MethodView):
    @blp.arguments(DevLoginSchema)
    @blp.doc(description="DEMO/TEST ONLY (ENABLE_DEV_LOGIN=1): skips Google and returns a one-time ticket for the e-mail. Disabled in production.")
    def post(self, data):
        if not current_app.config["ENABLE_DEV_LOGIN"]:
            abort(404, message="Not found.")
        email = data["email"].lower()
        domain = current_app.config.get("DEV_LOGIN_DOMAIN")
        if domain and not (email.endswith("@" + domain) or email.endswith("." + domain)):
            abort(403, message=f"Demo login only accepts @{domain} demo accounts. Use Google sign-in.")
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, full_name=data["full_name"] or email.split("@")[0].replace(".", " ").title())
            db.session.add(user)
            db.session.commit()
        return {"ticket": security.issue_ticket(user)}


@blp.route("/exchange")
class Exchange(MethodView):
    @blp.arguments(ExchangeSchema)
    @blp.response(200, TokenSchema)
    @blp.doc(description="The frontend trades the one-time ticket for tokens, or for a 2FA challenge when 2FA is enabled.")
    def post(self, data):
        uid = security.consume_ticket(data["ticket"])
        if not uid:
            abort(401, message="Invalid, used or expired ticket.")
        return _login_response(db.session.get(User, uid))


@blp.route("/2fa/setup")
class TwoFASetup(MethodView):
    @auth_required
    @blp.doc(description="Generates a TOTP secret and a QR code (otpauth:// URI). 2FA stays off until /2fa/enable confirms a first code.")
    def post(self):
        user = current_user()
        if user.two_factor_enabled:
            abort(409, message="Two-factor authentication is already enabled.")
        secret = security.new_totp_secret()
        user.totp_secret_enc = security.encrypt(secret)
        db.session.commit()
        uri = security.provisioning_uri(user, secret)
        return {"secret": secret, "otpauth_uri": uri, "qr_code": security.qr_png_data_uri(uri)}


@blp.route("/2fa/enable")
class TwoFAEnable(MethodView):
    @auth_required
    @blp.arguments(TwoFACodeSchema)
    def post(self, data):
        user = current_user()
        if user.two_factor_enabled or not user.totp_secret_enc:
            abort(409, message="Call /2fa/setup first (or 2FA is already enabled).")
        if not security.check_totp(security.decrypt(user.totp_secret_enc), data["code"]):
            abort(400, message="Wrong code. Check your authenticator app and the device clock.")
        user.two_factor_enabled = True
        codes = security.make_backup_codes(user)
        db.session.commit()
        return {"two_factor_enabled": True, "backup_codes": codes}


@blp.route("/2fa/verify")
class TwoFAVerify(MethodView):
    decorators = [limiter.limit(lambda: current_app.config["TWO_FA_LIMIT"])]   # brute-force protection

    @blp.arguments(TwoFAVerifySchema)
    @blp.response(200, TokenSchema)
    @blp.doc(description="Second step of login: the 6-digit TOTP code (or a single-use backup code) plus the temp token from /auth/exchange.")
    def post(self, data):
        try:
            claims = decode_token(data["temp_token"])
        except Exception:
            abort(401, message="Invalid or expired temp token.")
        if claims.get("purpose") != "2fa":
            abort(401, message="Invalid temp token.")
        user = db.session.get(User, int(claims["sub"]))
        if not user or not security.verify_second_factor(user, data["code"]):
            abort(401, message="Invalid verification code.")
        db.session.commit()
        return security.issue_tokens(user)


@blp.route("/2fa/disable")
class TwoFADisable(MethodView):
    @auth_required
    @blp.arguments(TwoFACodeSchema)
    def post(self, data):
        user = current_user()
        if not security.verify_second_factor(user, data["code"]):
            abort(401, message="Invalid verification code.")
        user.two_factor_enabled = False
        user.totp_secret_enc = None
        security.BackupCode.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        return {"two_factor_enabled": False}


@blp.route("/refresh")
class Refresh(MethodView):
    @blp.arguments(RefreshSchema)
    @blp.response(200, TokenSchema)
    @blp.doc(description="Trades a refresh token for a new access token. The refresh token is rotated: the old one stops working.")
    def post(self, data):
        uid = security.rotate_refresh(data["refresh_token"])
        if not uid:
            abort(401, message="Invalid, revoked or expired refresh token.")
        return security.issue_tokens(db.session.get(User, uid))


@blp.route("/logout")
class Logout(MethodView):
    @blp.arguments(RefreshSchema)
    @blp.response(204)
    def post(self, data):
        security.revoke_refresh(data["refresh_token"])
