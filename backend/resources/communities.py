import secrets
from collections import Counter

from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy import or_

from extensions import db
from models import (Cohort, Community, Invitation, Membership, Skill, User, UserSkill, Vouch)
from models.user import utcnow
from schemas import (CohortSchema, CohortUpdateSchema, CommunitySchema, CommunityUpdateSchema, InvitationSchema,
                     JoinSchema, MemberFilterArgs, MemberSchema, MemberUpdateSchema, PageArgs, page_schema)
from services import webhooks
from utils import (apply_updates, auth_required, current_user, get_community, get_membership, optional_user_id,
                   paginate, require_member)

blp = Blueprint("communities", __name__, url_prefix="/api/v1", description="Communities (tenants), cohorts, invitations, stats and map")
members_blp = Blueprint("members", __name__, url_prefix="/api/v1", description="Membership, trust (vouching) and the members directory")

VOUCHES_NEEDED = 2


def _visible_to(community, uid):
    if community.visibility == "public":
        return True
    return bool(uid and Membership.query.filter_by(user_id=uid, community_id=community.id).first())


# ---------------------------------------------------------------- communities
@blp.route("/communities")
class CommunityList(MethodView):
    @blp.arguments(PageArgs, location="query")
    @blp.response(200, page_schema(CommunitySchema, "CommunityPage"))
    def get(self, args):
        """Browse public communities."""
        q = Community.query.filter_by(visibility="public")
        search = request.args.get("q")
        if search:
            q = q.filter(Community.name.ilike(f"%{search}%"))
        return paginate(q.order_by(Community.name), "communities.CommunityList", args["page"], args["per_page"])

    @auth_required
    @blp.arguments(CommunitySchema)
    @blp.response(201, CommunitySchema)
    def post(self, data):
        """Create a community. The creator becomes its owner."""
        user = current_user()
        slug = data.get("slug")
        if not slug:
            import re
            slug = re.sub(r"[^a-z0-9]+", "-", data["name"].lower()).strip("-")
        if Community.query.filter_by(slug=slug).first():
            abort(409, message=f"The slug '{slug}' is already taken.")
        data["slug"] = slug
        c = Community(**data)
        db.session.add(c)
        db.session.flush()
        db.session.add(Membership(user_id=user.id, community_id=c.id, role="owner", status="verified"))
        db.session.commit()
        return c


@blp.route("/communities/<slug>")
class CommunityDetail(MethodView):
    @blp.response(200, CommunitySchema)
    def get(self, slug):
        c = get_community(slug)
        if not _visible_to(c, optional_user_id()):
            abort(404, message="Community not found.")
        return c

    @auth_required
    @blp.arguments(CommunityUpdateSchema)
    @blp.response(200, CommunitySchema)
    def patch(self, data, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        apply_updates(c, data)
        db.session.commit()
        return c

    @auth_required
    @blp.response(204)
    def delete(self, slug):
        c = get_community(slug)
        require_member(c, current_user(), "owner")
        db.session.delete(c)
        db.session.commit()


# ---------------------------------------------------------------- cohorts
@blp.route("/communities/<slug>/cohorts")
class CohortList(MethodView):
    @blp.response(200, CohortSchema(many=True))
    def get(self, slug):
        c = get_community(slug)
        if not _visible_to(c, optional_user_id()):
            abort(404, message="Community not found.")
        return Cohort.query.filter_by(community_id=c.id).order_by(Cohort.year.desc()).all()

    @auth_required
    @blp.arguments(CohortSchema)
    @blp.response(201, CohortSchema)
    def post(self, data, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        cohort = Cohort(community_id=c.id, **data)
        db.session.add(cohort)
        db.session.commit()
        return cohort


def _cohort(c, cohort_id):
    co = Cohort.query.filter_by(id=cohort_id, community_id=c.id).first()
    if not co:
        abort(404, message="Cohort not found in this community.")
    return co


@blp.route("/communities/<slug>/cohorts/<int:cohort_id>")
class CohortDetail(MethodView):
    @auth_required
    @blp.arguments(CohortUpdateSchema)
    @blp.response(200, CohortSchema)
    def patch(self, data, slug, cohort_id):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        co = _cohort(c, cohort_id)
        apply_updates(co, data)
        db.session.commit()
        return co

    @auth_required
    @blp.response(204)
    def delete(self, slug, cohort_id):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        co = _cohort(c, cohort_id)
        Membership.query.filter_by(cohort_id=co.id).update({"cohort_id": None})
        db.session.delete(co)
        db.session.commit()


# ---------------------------------------------------------------- join
@blp.route("/communities/<slug>/join")
class JoinCommunity(MethodView):
    @auth_required
    @blp.arguments(JoinSchema)
    @blp.response(201, MemberSchema)
    @blp.doc(description="With a valid invite code you are verified at once. Without one you become 'pending' and need 2 vouches (or an admin's approval). Private communities require a code.")
    def post(self, data, slug):
        user, c = current_user(), get_community(slug)
        if get_membership(user, c):
            abort(409, message="You already have a membership in this community.")
        status, cohort_id = "pending", data["cohort_id"]
        if data["invite_code"]:
            inv = Invitation.query.filter_by(community_id=c.id, code=data["invite_code"]).first()
            if not inv or not inv.usable:
                abort(400, message="Invalid, expired or fully used invite code.")
            inv.uses += 1
            status, cohort_id = "verified", inv.cohort_id or cohort_id
        elif c.visibility == "private":
            abort(403, message="This community is private: an invite code is required.")
        if cohort_id:
            _cohort(c, cohort_id)
        m = Membership(user_id=user.id, community_id=c.id, status=status, cohort_id=cohort_id)
        db.session.add(m)
        db.session.commit()
        if status == "verified":
            webhooks.dispatch(c.id, "member.verified", {"community": c.slug, "user_id": user.id, "full_name": user.full_name})
        return m


# ---------------------------------------------------------------- invitations
@blp.route("/communities/<slug>/invitations")
class InvitationList(MethodView):
    @auth_required
    @blp.response(200, InvitationSchema(many=True))
    def get(self, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        return c.invitations

    @auth_required
    @blp.arguments(InvitationSchema)
    @blp.response(201, InvitationSchema)
    def post(self, data, slug):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        if data.get("cohort_id"):
            _cohort(c, data["cohort_id"])
        inv = Invitation(community_id=c.id, code=secrets.token_urlsafe(8), **data)
        db.session.add(inv)
        db.session.commit()
        return inv


@blp.route("/communities/<slug>/invitations/<int:inv_id>")
class InvitationDetail(MethodView):
    @auth_required
    @blp.response(204)
    def delete(self, slug, inv_id):
        c = get_community(slug)
        require_member(c, current_user(), "admin")
        inv = Invitation.query.filter_by(id=inv_id, community_id=c.id).first()
        if not inv:
            abort(404, message="Invitation not found.")
        db.session.delete(inv)
        db.session.commit()


# ---------------------------------------------------------------- stats & map
@blp.route("/communities/<slug>/stats")
class CommunityStats(MethodView):
    @auth_required
    def get(self, slug):
        c = get_community(slug)
        require_member(c, current_user())
        verified = [m for m in c.memberships if m.is_verified]
        skills = Counter(l.skill.name for m in verified for l in m.user.skill_links if l.kind == "has")
        return {
            "total_members": len(verified),
            "pending_members": sum(1 for m in c.memberships if m.status == "pending"),
            "mentors_available": sum(1 for m in verified if m.user.open_to_mentor),
            "members_per_cohort": [{"cohort": k, "count": v} for k, v in
                                   Counter(m.cohort.label if m.cohort else "No cohort" for m in verified).most_common()],
            "top_skills": [{"skill": k, "count": v} for k, v in skills.most_common(8)],
            "top_cities": [{"city": k, "count": v} for k, v in
                           Counter(m.user.city for m in verified if m.user.city).most_common(8)],
            "industries": [{"industry": k, "count": v} for k, v in
                           Counter(m.user.industry for m in verified if m.user.industry).most_common(8)],
            "open_opportunities": len(c.opportunities),
            "events": len(c.events),
        }


@blp.route("/communities/<slug>/map")
class CommunityMap(MethodView):
    @auth_required
    @blp.doc(description="City-level locations only (never exact addresses), one point per city.")
    def get(self, slug):
        c = get_community(slug)
        require_member(c, current_user())
        points = {}
        for m in c.memberships:
            u = m.user
            if m.is_verified and u.latitude is not None:
                p = points.setdefault(u.city, {"city": u.city, "country": u.country, "latitude": u.latitude,
                                               "longitude": u.longitude, "count": 0, "members": []})
                p["count"] += 1
                p["members"].append({"id": u.id, "full_name": u.full_name})
        return {"points": sorted(points.values(), key=lambda p: -p["count"])}


# ================================================================ members
@members_blp.route("/communities/<slug>/members")
class MemberList(MethodView):
    @auth_required
    @blp.arguments(MemberFilterArgs, location="query")
    @blp.response(200, page_schema(MemberSchema, "MemberPage"))
    @blp.doc(description="The directory. Filter by q (name), cohort_id, skill, city, industry. Pending members are visible only to admins (status=pending).")
    def get(self, args, slug):
        c = get_community(slug)
        me = require_member(c, current_user())
        q = Membership.query.join(User).filter(Membership.community_id == c.id)
        status = args.get("status") or "verified"
        if status != "verified" and not me.has_role("admin"):
            # any member may see who is waiting, so they can vouch; only admins see suspended ones
            if status == "suspended":
                abort(403, message="Admins only.")
        q = q.filter(Membership.status == status)
        if args.get("q"):
            q = q.filter(User.full_name.ilike(f"%{args['q']}%"))
        if args.get("cohort_id"):
            q = q.filter(Membership.cohort_id == args["cohort_id"])
        if args.get("city"):
            q = q.filter(User.city.ilike(args["city"]))
        if args.get("industry"):
            q = q.filter(User.industry.ilike(args["industry"]))
        if args.get("skill"):
            q = q.filter(User.id.in_(
                db.session.query(UserSkill.user_id).join(Skill).filter(
                    db.func.lower(Skill.name) == args["skill"].lower(), UserSkill.kind == "has")))
        extra = {k: v for k, v in args.items() if k not in ("page", "per_page")}
        return paginate(q.order_by(User.full_name), "members.MemberList", args["page"], args["per_page"], slug=slug, **extra)


def _target(c, user_id):
    m = Membership.query.filter_by(community_id=c.id, user_id=user_id).first()
    if not m:
        abort(404, message="Member not found.")
    return m


@members_blp.route("/communities/<slug>/members/<int:user_id>")
class MemberDetail(MethodView):
    @auth_required
    @blp.response(200, MemberSchema)
    def get(self, slug, user_id):
        c = get_community(slug)
        require_member(c, current_user())
        return _target(c, user_id)

    @auth_required
    @blp.arguments(MemberUpdateSchema)
    @blp.response(200, MemberSchema)
    @blp.doc(description="Admins approve/suspend members and change roles. Only the owner can grant or remove 'owner'/'admin'.")
    def patch(self, data, slug, user_id):
        c = get_community(slug)
        me = require_member(c, current_user(), "admin")
        m = _target(c, user_id)
        if m.role == "owner" and me.role != "owner":
            abort(403, message="Only the owner can modify the owner.")
        if data.get("role") in ("admin", "owner") and me.role != "owner":
            abort(403, message="Only the owner can grant admin or owner roles.")
        if "cohort_id" in data and data["cohort_id"]:
            _cohort(c, data["cohort_id"])
        was_verified = m.is_verified
        if data.get("role") == "owner":   # transfer of ownership
            me.role = "admin"
        apply_updates(m, data)
        db.session.commit()
        if m.is_verified and not was_verified:
            webhooks.dispatch(c.id, "member.verified", {"community": c.slug, "user_id": m.user_id, "full_name": m.user.full_name})
        return m

    @auth_required
    @blp.response(204)
    def delete(self, slug, user_id):
        c = get_community(slug)
        me = require_member(c, current_user())
        m = _target(c, user_id)
        if m.user_id != me.user_id and not me.has_role("admin"):
            abort(403, message="Only admins can remove other members.")
        if m.role == "owner":
            abort(409, message="Transfer ownership before removing the owner.")
        Vouch.query.filter(or_(Vouch.voucher_id == m.id, Vouch.candidate_id == m.id)).delete()
        db.session.delete(m)
        db.session.commit()


@members_blp.route("/communities/<slug>/members/<int:user_id>/vouch")
class Vouching(MethodView):
    @auth_required
    @blp.response(200, MemberSchema)
    @blp.doc(description="A verified member vouches for a pending one. After 2 vouches the candidate becomes verified.")
    def post(self, slug, user_id):
        c = get_community(slug)
        me = require_member(c, current_user())
        cand = _target(c, user_id)
        if cand.status != "pending":
            abort(409, message="Only pending members can be vouched for.")
        if cand.id == me.id:
            abort(400, message="You cannot vouch for yourself.")
        if Vouch.query.filter_by(voucher_id=me.id, candidate_id=cand.id).first():
            abort(409, message="You already vouched for this member.")
        db.session.add(Vouch(voucher_id=me.id, candidate_id=cand.id))
        db.session.flush()
        db.session.refresh(cand)
        became_verified = len(cand.vouches_received) >= VOUCHES_NEEDED
        if became_verified:
            cand.status = "verified"
        db.session.commit()
        if became_verified:
            webhooks.dispatch(c.id, "member.verified", {"community": c.slug, "user_id": cand.user_id, "full_name": cand.user.full_name})
        return cand
