"""Tokens, TOTP (RFC 6238) and secret encryption."""
import base64
import hashlib
import secrets
from datetime import timedelta

import pyotp
import qrcode
import io
from cryptography.fernet import Fernet
from flask import current_app
from flask_jwt_extended import create_access_token

from extensions import db
from models import AuthTicket, BackupCode, RefreshToken
from models.user import utcnow


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


# --- encryption of TOTP secrets at rest --------------------------------------------------
def _fernet() -> Fernet:
    key = base64.urlsafe_b64encode(hashlib.sha256(current_app.config["SECRET_KEY"].encode()).digest())
    return Fernet(key)


def encrypt(text: str) -> str:
    return _fernet().encrypt(text.encode()).decode()


def decrypt(token: str) -> str:
    return _fernet().decrypt(token.encode()).decode()


# --- one-time ticket (Google callback -> frontend) ---------------------------------------
def issue_ticket(user) -> str:
    raw = secrets.token_urlsafe(32)
    db.session.add(AuthTicket(user_id=user.id, ticket_hash=sha256(raw),
                              expires_at=utcnow() + timedelta(seconds=current_app.config["TICKET_SECONDS"])))
    db.session.commit()
    return raw


def consume_ticket(raw: str):
    t = AuthTicket.query.filter_by(ticket_hash=sha256(raw)).first()
    if not t or t.used or t.expires_at < utcnow():
        return None
    t.used = True
    db.session.commit()
    return t.user_id


# --- access + refresh tokens ---------------------------------------------------------------
def issue_tokens(user) -> dict:
    access = create_access_token(identity=str(user.id))
    raw = secrets.token_urlsafe(48)
    db.session.add(RefreshToken(user_id=user.id, token_hash=sha256(raw),
                                expires_at=utcnow() + timedelta(days=current_app.config["REFRESH_TOKEN_DAYS"])))
    db.session.commit()
    return {"access_token": access, "refresh_token": raw, "token_type": "Bearer",
            "expires_in": current_app.config["JWT_ACCESS_TOKEN_EXPIRES"]}


def rotate_refresh(raw: str):
    """Validate a refresh token, revoke it and return the user id (rotation)."""
    t = RefreshToken.query.filter_by(token_hash=sha256(raw)).first()
    if not t or t.revoked or t.expires_at < utcnow():
        return None
    t.revoked = True
    db.session.commit()
    return t.user_id


def revoke_refresh(raw: str) -> None:
    t = RefreshToken.query.filter_by(token_hash=sha256(raw)).first()
    if t:
        t.revoked = True
        db.session.commit()


def temp_2fa_token(user) -> str:
    """Short-lived token proving factor 1 passed; only valid for /auth/2fa/verify."""
    return create_access_token(identity=str(user.id), additional_claims={"purpose": "2fa"},
                               expires_delta=timedelta(seconds=current_app.config["TWO_FA_TOKEN_SECONDS"]))


# --- TOTP ----------------------------------------------------------------------------------
def new_totp_secret() -> str:
    return pyotp.random_base32()


def provisioning_uri(user, secret: str) -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="Nestwork")


def qr_png_data_uri(uri: str) -> str:
    buf = io.BytesIO()
    qrcode.make(uri).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def check_totp(secret: str, code: str) -> bool:
    # valid_window=1 -> accept the previous/next 30 s step to tolerate clock drift
    return bool(code) and pyotp.TOTP(secret).verify(code.strip(), valid_window=1)


def make_backup_codes(user, count=8) -> list:
    BackupCode.query.filter_by(user_id=user.id).delete()
    codes = [f"{secrets.token_hex(2)}-{secrets.token_hex(2)}" for _ in range(count)]
    for c in codes:
        db.session.add(BackupCode(user_id=user.id, code_hash=sha256(c)))
    return codes


def use_backup_code(user, code: str) -> bool:
    bc = BackupCode.query.filter_by(user_id=user.id, code_hash=sha256(code.strip().lower()), used_at=None).first()
    if not bc:
        return False
    bc.used_at = utcnow()
    return True


def verify_second_factor(user, code: str) -> bool:
    if not user.two_factor_enabled or not user.totp_secret_enc:
        return False
    if check_totp(decrypt(user.totp_secret_enc), code):
        return True
    return use_backup_code(user, code)
