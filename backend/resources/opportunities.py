from flask.views import MethodView
from flask_smorest import Blueprint, abort

from extensions import db
from models import Opportunity
from schemas import (OpportunityFilterArgs, OpportunitySchema, OpportunityUpdateSchema, page_schema)
from services import webhooks
from utils import apply_updates, auth_required, current_user, get_community, paginate, require_member

blp = Blueprint("opportunities", __name__, url_prefix="/api/v1", description="Jobs, internships and freelance gigs posted by alumni")


@blp.route("/communities/<slug>/opportunities")
class OpportunityList(MethodView):
    @auth_required
    @blp.arguments(OpportunityFilterArgs, location="query")
    @blp.response(200, page_schema(OpportunitySchema, "OpportunityPage"))
    def get(self, args, slug):
        c = get_community(slug)
        require_member(c, current_user())
        q = Opportunity.query.filter_by(community_id=c.id)
        if args.get("type"):
            q = q.filter_by(type=args["type"])
        if args.get("city"):
            q = q.filter(Opportunity.city.ilike(args["city"]))
        if "remote" in args:
            q = q.filter_by(remote=args["remote"])
        extra = {k: v for k, v in args.items() if k not in ("page", "per_page")}
        return paginate(q.order_by(Opportunity.created_at.desc()), "opportunities.OpportunityList",
                        args["page"], args["per_page"], slug=slug, **extra)

    @auth_required
    @blp.arguments(OpportunitySchema)
    @blp.response(201, OpportunitySchema)
    def post(self, data, slug):
        c = get_community(slug)
        me = require_member(c, current_user())
        opp = Opportunity(community_id=c.id, poster_id=me.user_id, **data)
        db.session.add(opp)
        db.session.commit()
        webhooks.dispatch(c.id, "opportunity.created", {"id": opp.id, "title": opp.title, "company": opp.company,
                                                       "type": opp.type, "community": c.slug})
        return opp


def _get(opp_id):
    opp = db.session.get(Opportunity, opp_id)
    if not opp:
        abort(404, message="Opportunity not found.")
    return opp


@blp.route("/opportunities/<int:opp_id>")
class OpportunityDetail(MethodView):
    @auth_required
    @blp.response(200, OpportunitySchema)
    def get(self, opp_id):
        opp = _get(opp_id)
        require_member(opp.community, current_user())
        return opp

    @auth_required
    @blp.arguments(OpportunityUpdateSchema)
    @blp.response(200, OpportunitySchema)
    def patch(self, data, opp_id):
        opp = _get(opp_id)
        me = require_member(opp.community, current_user())
        if opp.poster_id != me.user_id and not me.has_role("admin"):
            abort(403, message="Only the author or an admin can edit this opportunity.")
        apply_updates(opp, data)
        db.session.commit()
        return opp

    @auth_required
    @blp.response(204)
    def delete(self, opp_id):
        opp = _get(opp_id)
        me = require_member(opp.community, current_user())
        if opp.poster_id != me.user_id and not me.has_role("admin"):
            abort(403, message="Only the author or an admin can delete this opportunity.")
        db.session.delete(opp)
        db.session.commit()
