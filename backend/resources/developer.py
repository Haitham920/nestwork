import secrets

from flask import current_app
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from extensions import db, limiter
from models import ApiKey, Event, Opportunity, Webhook
from schemas import (ApiKeyCreateSchema, ApiKeySchema, EventSchema, OpportunityFilterArgs, OpportunitySchema, PageArgs,
                     WebhookCreateSchema, WebhookSchema, page_schema)
from services import webhooks as wh
from services.security import sha256
from utils import api_key_auth, auth_required, current_user, get_community, paginate, require_member

blp = Blueprint("developer", __name__, url_prefix="/api/v1", description="Developer platform: API keys, HMAC-signed webhooks and the public read-only API")


@blp.route("/communities/<slug>/api-keys")
class ApiKeyList(MethodView):
    @auth_required
    @blp.response(200, ApiKeySchema(many=True))
    def get(self, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        return c.api_keys

    @auth_required
    @blp.arguments(ApiKeyCreateSchema)
    @blp.response(201, ApiKeySchema)
    @blp.doc(description="The key is returned ONCE in this response. Only its SHA-256 hash is stored.")
    def post(self, data, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        raw = "nw_" + secrets.token_urlsafe(32)
        key = ApiKey(community_id=c.id, name=data["name"], prefix=raw[:10], key_hash=sha256(raw),
                     scopes=",".join(data["scopes"]))
        db.session.add(key)
        db.session.commit()
        key.key = raw
        return key


@blp.route("/communities/<slug>/api-keys/<int:key_id>")
class ApiKeyDetail(MethodView):
    @auth_required
    @blp.response(204)
    def delete(self, slug, key_id):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        key = ApiKey.query.filter_by(id=key_id, community_id=c.id).first()
        if not key:
            abort(404, message="API key not found.")
        key.revoked = True
        db.session.commit()


@blp.route("/communities/<slug>/webhooks")
class WebhookList(MethodView):
    @auth_required
    @blp.response(200, WebhookSchema(many=True))
    def get(self, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        return c.webhooks

    @auth_required
    @blp.arguments(WebhookCreateSchema)
    @blp.response(201, WebhookSchema)
    def post(self, data, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        hook = Webhook(community_id=c.id, url=data["url"], events=",".join(data["events"]),
                       secret="whsec_" + secrets.token_urlsafe(24))
        db.session.add(hook)
        db.session.commit()
        return hook


def _hook(c, hook_id):
    hook = Webhook.query.filter_by(id=hook_id, community_id=c.id).first()
    if not hook:
        abort(404, message="Webhook not found.")
    return hook


@blp.route("/communities/<slug>/webhooks/<int:hook_id>")
class WebhookDetail(MethodView):
    @auth_required
    @blp.response(204)
    def delete(self, slug, hook_id):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        db.session.delete(_hook(c, hook_id))
        db.session.commit()


@blp.route("/communities/<slug>/webhooks/<int:hook_id>/test")
class WebhookTest(MethodView):
    @auth_required
    @blp.doc(description="Sends a signed 'ping' event to the receiver and reports the HTTP status it answered with.")
    def post(self, slug, hook_id):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        return {"delivered_to": _hook(c, hook_id).url, "response": wh.deliver_test(_hook(c, hook_id))}


def _public_limit():
    return current_app.config["PUBLIC_API_LIMIT"]


@blp.route("/public/communities/<slug>/opportunities")
class PublicOpportunities(MethodView):
    decorators = [limiter.limit(_public_limit)]

    @blp.arguments(OpportunityFilterArgs, location="query")
    @blp.response(200, page_schema(OpportunitySchema, "PublicOpportunityPage"))
    @blp.doc(description="For a community's own website. Send your key in the X-API-Key header. Free tier: 100 requests/hour (then 429).",
             parameters=[{"in": "header", "name": "X-API-Key", "required": True, "schema": {"type": "string"}}])
    @api_key_auth("read:opportunities")
    def get(self, args, slug):
        c = get_community(slug)
        q = Opportunity.query.filter_by(community_id=c.id)
        if args.get("type"):
            q = q.filter_by(type=args["type"])
        return paginate(q.order_by(Opportunity.created_at.desc()), "developer.PublicOpportunities",
                        args["page"], args["per_page"], slug=slug)


@blp.route("/public/communities/<slug>/events")
class PublicEvents(MethodView):
    decorators = [limiter.limit(_public_limit)]

    @blp.arguments(PageArgs, location="query")
    @blp.response(200, page_schema(EventSchema, "PublicEventPage"))
    @blp.doc(parameters=[{"in": "header", "name": "X-API-Key", "required": True, "schema": {"type": "string"}}])
    @api_key_auth("read:events")
    def get(self, args, slug):
        c = get_community(slug)
        return paginate(Event.query.filter_by(community_id=c.id).order_by(Event.starts_at), "developer.PublicEvents",
                        args["page"], args["per_page"], slug=slug)
