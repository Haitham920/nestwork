from flask.views import MethodView
from flask_smorest import Blueprint, abort

from extensions import db
from models import Membership, Mentorship, User
from schemas import MentorSchema, MentorshipCreateSchema, MentorshipSchema, MentorshipUpdateSchema
from services.matching import score
from utils import auth_required, current_user, get_community, get_membership, require_member

blp = Blueprint("mentorship", __name__, url_prefix="/api/v1", description="Mentor suggestions with a transparent match score, and the mentorship lifecycle")


@blp.route("/communities/<slug>/mentors")
class MentorList(MethodView):
    @auth_required
    @blp.response(200, MentorSchema(many=True))
    @blp.doc(description="Members who are open to mentor, ranked by match score for you. Each result explains its score (breakdown + why).")
    def get(self, slug):
        c = get_community(slug)
        me = require_member(c, current_user())
        me_user = me.user
        out = []
        for m in c.memberships:
            if m.is_verified and m.user_id != me.user_id and m.user.open_to_mentor:
                r = score(me_user, m.user, me, m)
                out.append({"user": m.user, **r})
        return sorted(out, key=lambda r: -r["score"])


@blp.route("/communities/<slug>/mentorships")
class MentorshipCreate(MethodView):
    @auth_required
    @blp.arguments(MentorshipCreateSchema)
    @blp.response(201, MentorshipSchema)
    def post(self, data, slug):
        c = get_community(slug)
        me = require_member(c, current_user())
        mentor_m = get_membership(db.session.get(User, data["mentor_id"]) or User(id=-1), c)
        if not mentor_m or not mentor_m.is_verified or not mentor_m.user.open_to_mentor:
            abort(400, message="This member is not an available mentor in this community.")
        if data["mentor_id"] == me.user_id:
            abort(400, message="You cannot mentor yourself.")
        dup = Mentorship.query.filter(Mentorship.community_id == c.id, Mentorship.mentor_id == data["mentor_id"],
                                      Mentorship.mentee_id == me.user_id,
                                      Mentorship.status.in_(["requested", "accepted"])).first()
        if dup:
            abort(409, message="You already have an open mentorship with this mentor.")
        ms = Mentorship(community_id=c.id, mentor_id=data["mentor_id"], mentee_id=me.user_id, topic=data["topic"],
                        match_score=score(me.user, mentor_m.user, me, mentor_m)["score"])
        db.session.add(ms)
        db.session.commit()
        return ms


TRANSITIONS = {  # status -> (who may do it, allowed from)
    "accepted": ("mentor", {"requested"}),
    "declined": ("mentor", {"requested"}),
    "completed": ("either", {"accepted"}),
}


@blp.route("/mentorships/<int:mentorship_id>")
class MentorshipDetail(MethodView):
    @auth_required
    @blp.response(200, MentorshipSchema)
    def get(self, mentorship_id):
        return _mine(mentorship_id)

    @auth_required
    @blp.arguments(MentorshipUpdateSchema)
    @blp.response(200, MentorshipSchema)
    def patch(self, data, mentorship_id):
        ms = _mine(mentorship_id)
        uid = current_user().id
        who, allowed_from = TRANSITIONS[data["status"]]
        if who == "mentor" and ms.mentor_id != uid:
            abort(403, message="Only the mentor can accept or decline a request.")
        if ms.status not in allowed_from:
            abort(409, message=f"A '{ms.status}' mentorship cannot become '{data['status']}'.")
        ms.status = data["status"]
        db.session.commit()
        return ms


def _mine(mentorship_id):
    ms = db.session.get(Mentorship, mentorship_id)
    uid = current_user().id
    if not ms or uid not in (ms.mentor_id, ms.mentee_id):
        abort(404, message="Mentorship not found.")
    return ms
