from flask.views import MethodView
from flask_smorest import Blueprint, abort

from extensions import db
from models import Community, Experience, Membership, Mentorship, Skill, User, UserSkill
from schemas import (CommunitySchema, ExperienceSchema, ExperienceUpdateSchema, MentorshipSchema, PublicUserSchema,
                     SkillsSchema, UserSchema)
from services.geocoding import geocode
from utils import auth_required, current_user

blp = Blueprint("me", __name__, url_prefix="/api/v1", description="My account, profile, career timeline and skills")


def apply_city(user, city):
    """Geocode once, when the city changes, and store the result (Nominatim allows 1 request/second)."""
    user.city = city
    geo = geocode(city) if city else None
    user.latitude, user.longitude, user.country = (geo if geo else (None, None, None))


def _dedupe(names):
    seen = {}
    for n in names:
        if n.strip():
            seen.setdefault(n.strip().lower(), n.strip())
    return list(seen.values())


@blp.route("/me")
class Me(MethodView):
    @auth_required
    @blp.response(200, UserSchema)
    def get(self):
        return current_user()

    @auth_required
    @blp.arguments(UserSchema(partial=True))
    @blp.response(200, UserSchema)
    def patch(self, data):
        user = current_user()
        if "city" in data and data["city"] != user.city:
            apply_city(user, data.pop("city"))
        for k, v in data.items():
            setattr(user, k, v)
        db.session.commit()
        return user


@blp.route("/me/experiences")
class MyExperiences(MethodView):
    @auth_required
    @blp.response(200, ExperienceSchema(many=True))
    def get(self):
        return current_user().experiences

    @auth_required
    @blp.arguments(ExperienceSchema)
    @blp.response(201, ExperienceSchema)
    def post(self, data):
        exp = Experience(user_id=current_user().id, **data)
        db.session.add(exp)
        db.session.commit()
        return exp


def _my_experience(exp_id):
    exp = db.session.get(Experience, exp_id)
    if not exp or exp.user_id != current_user().id:
        abort(404, message="Experience not found.")
    return exp


@blp.route("/me/experiences/<int:exp_id>")
class MyExperience(MethodView):
    @auth_required
    @blp.arguments(ExperienceUpdateSchema)
    @blp.response(200, ExperienceSchema)
    def patch(self, data, exp_id):
        exp = _my_experience(exp_id)
        for k, v in data.items():
            setattr(exp, k, v)
        db.session.commit()
        return exp

    @auth_required
    @blp.response(204)
    def delete(self, exp_id):
        db.session.delete(_my_experience(exp_id))
        db.session.commit()


@blp.route("/me/skills")
class MySkills(MethodView):
    @auth_required
    @blp.arguments(SkillsSchema)
    @blp.response(200, SkillsSchema)
    @blp.doc(description="PUT replaces both lists, so repeating the same request gives the same result (idempotent).")
    def put(self, data):
        user = current_user()
        UserSkill.query.filter_by(user_id=user.id).delete()
        for kind, names in (("has", data["skills"]), ("wants", data["wants_to_learn"])):
            for name in _dedupe(names):
                skill = Skill.query.filter(db.func.lower(Skill.name) == name.lower()).first()
                if not skill:
                    skill = Skill(name=name)
                    db.session.add(skill)
                    db.session.flush()
                db.session.add(UserSkill(user_id=user.id, skill_id=skill.id, kind=kind))
        db.session.commit()
        db.session.refresh(user)
        return {"skills": user.skills("has"), "wants_to_learn": user.skills("wants")}


@blp.route("/me/communities")
class MyCommunities(MethodView):
    @auth_required
    def get(self):
        user = current_user()
        out = []
        for m in user.memberships:
            d = CommunitySchema().dump(m.community)
            d["my_role"], d["my_status"] = m.role, m.status
            out.append(d)
        return {"items": out}


@blp.route("/me/mentorships")
class MyMentorships(MethodView):
    @auth_required
    def get(self):
        uid = current_user().id
        q = Mentorship.query
        schema = MentorshipSchema(many=True)
        return {"as_mentor": schema.dump(q.filter_by(mentor_id=uid).all()),
                "as_mentee": schema.dump(q.filter_by(mentee_id=uid).all())}


@blp.route("/users/<int:user_id>")
class PublicProfile(MethodView):
    @auth_required
    @blp.doc(description="Full profile for people who share a verified community with you; just name and picture for everyone else.")
    def get(self, user_id):
        target = db.session.get(User, user_id)
        if not target:
            abort(404, message="User not found.")
        me = current_user()
        mine = {m.community_id for m in me.memberships if m.is_verified}
        shared = any(m.community_id in mine for m in target.memberships if m.is_verified)
        if target.id == me.id or shared:
            d = UserSchema(exclude=("email", "two_factor_enabled")).dump(target)
            d["visibility"] = "full"
            return d
        d = PublicUserSchema().dump(target)
        d["visibility"] = "limited"
        return d
