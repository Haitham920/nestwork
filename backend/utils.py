"""Access control, pagination and small helpers shared by every resource."""
from datetime import datetime
from functools import wraps

from flask import request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required, verify_jwt_in_request
from flask_smorest import abort

from extensions import db
from links import page_links
from models import ApiKey, Community, Membership, User
from models.user import utcnow
from services.security import sha256


def optional_user_id():
    try:
        verify_jwt_in_request(optional=True)
        ident = get_jwt_identity()
        return int(ident) if ident and get_jwt().get("purpose") != "2fa" else None
    except Exception:
        return None


def auth_required(fn):
    """Valid access token required; the short-lived 2FA temp token is rejected here."""
    @wraps(fn)
    @jwt_required()
    def wrapper(*a, **kw):
        if get_jwt().get("purpose") == "2fa":
            abort(401, message="Complete two-factor verification first.")
        return fn(*a, **kw)
    return wrapper


def current_user() -> User:
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        abort(401, message="Unknown user.")
    return user


def get_community(slug) -> Community:
    c = Community.query.filter_by(slug=slug).first()
    if not c:
        abort(404, message="Community not found.")
    return c


def get_membership(user, community):
    return Membership.query.filter_by(user_id=user.id, community_id=community.id).first()


def require_member(community, user, minimum="member") -> Membership:
    """Multi-tenancy guard: the caller must be a verified member (with at least `minimum` role) of THIS community."""
    m = get_membership(user, community)
    if not m or m.status == "suspended":
        # private communities pretend not to exist to outsiders
        abort(404 if community.visibility == "private" and not m else 403,
              message="Community not found." if community.visibility == "private" and not m
              else "You are not a member of this community.")
    if not m.is_verified:
        abort(403, message="Your membership is still pending verification.")
    if not m.has_role(minimum):
        abort(403, message=f"This action requires the '{minimum}' role.")
    return m


def paginate(query, endpoint, page, per_page, **link_kw):
    total = query.count()
    items = query.limit(per_page).offset((page - 1) * per_page).all()
    pages = max(1, -(-total // per_page))
    return {"items": items, "page": page, "per_page": per_page, "total": total, "pages": pages,
            "_links": page_links(endpoint, page, pages, per_page=per_page, **link_kw)}


def api_key_auth(scope):
    """Decorator for /public endpoints: X-API-Key header, scoped to one community."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            slug = kw["slug"]
            raw = request.headers.get("X-API-Key")
            if not raw:
                abort(401, message="Missing X-API-Key header.")
            key = ApiKey.query.filter_by(key_hash=sha256(raw), revoked=False).first()
            if not key:
                abort(401, message="Invalid or revoked API key.")
            if key.community.slug != slug:
                abort(403, message="This API key belongs to another community.")
            if scope not in key.scopes.split(","):
                abort(403, message=f"This API key lacks the '{scope}' scope.")
            key.last_used_at = utcnow()
            db.session.commit()
            return fn(*a, **kw)
        return wrapper
    return deco


def apply_updates(obj, data, skip=()):
    for k, v in data.items():
        if k not in skip:
            setattr(obj, k, v)
