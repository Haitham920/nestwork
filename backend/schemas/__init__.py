from marshmallow import Schema, ValidationError, fields, post_load, validate, validates_schema

import links


def page_schema(item_schema, name):
    """Envelope used by every list endpoint: items + pagination info + HATEOAS links."""
    return Schema.from_dict({
        "items": fields.List(fields.Nested(item_schema)),
        "page": fields.Int(), "per_page": fields.Int(), "total": fields.Int(), "pages": fields.Int(),
        "_links": fields.Dict(keys=fields.Str(), values=fields.Str(), data_key="_links"),
    }, name=name)


class PageArgs(Schema):
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))


# ---------------- auth ----------------
class ExchangeSchema(Schema):
    ticket = fields.Str(required=True)


class DevLoginSchema(Schema):
    email = fields.Email(required=True)
    full_name = fields.Str(load_default=None)


class TwoFAVerifySchema(Schema):
    temp_token = fields.Str(required=True)
    code = fields.Str(required=True)


class TwoFACodeSchema(Schema):
    code = fields.Str(required=True)


class RefreshSchema(Schema):
    refresh_token = fields.Str(required=True)


class TokenSchema(Schema):
    access_token = fields.Str()
    refresh_token = fields.Str()
    token_type = fields.Str()
    expires_in = fields.Int()
    two_factor_required = fields.Bool()
    temp_token = fields.Str()


# ---------------- profiles ----------------
class ExperienceSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    organization = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    city = fields.Str(allow_none=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date(allow_none=True)

    @validates_schema
    def check_dates(self, data, **kw):
        if data.get("end_date") and data.get("start_date") and data["end_date"] < data["start_date"]:
            raise ValidationError("end_date must be after start_date", "end_date")


class ExperienceUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=120))
    organization = fields.Str(validate=validate.Length(min=1, max=120))
    city = fields.Str(allow_none=True)
    start_date = fields.Date()
    end_date = fields.Date(allow_none=True)


class UserSchema(Schema):
    """Full profile, only ever shown to its owner or to fellow members."""
    id = fields.Int(dump_only=True)
    email = fields.Email(dump_only=True)
    full_name = fields.Str(validate=validate.Length(min=1, max=120))
    avatar_url = fields.Str(allow_none=True)
    headline = fields.Str(allow_none=True, validate=validate.Length(max=160))
    city = fields.Str(allow_none=True, validate=validate.Length(max=80))
    country = fields.Str(dump_only=True)
    industry = fields.Str(allow_none=True, validate=validate.Length(max=80))
    open_to_mentor = fields.Bool()
    two_factor_enabled = fields.Bool(dump_only=True)
    skills = fields.Method("get_skills", dump_only=True)
    wants_to_learn = fields.Method("get_wants", dump_only=True)
    experiences = fields.List(fields.Nested(ExperienceSchema), dump_only=True)
    created_at = fields.DateTime(dump_only=True)

    def get_skills(self, u):
        return u.skills("has")

    def get_wants(self, u):
        return u.skills("wants")


class PublicUserSchema(Schema):
    """What a stranger may see: nothing but a name and a picture."""
    id = fields.Int()
    full_name = fields.Str()
    avatar_url = fields.Str()


class SkillsSchema(Schema):
    skills = fields.List(fields.Str(validate=validate.Length(min=1, max=60)), load_default=list)
    wants_to_learn = fields.List(fields.Str(validate=validate.Length(min=1, max=60)), load_default=list)


# ---------------- communities ----------------
class CommunitySchema(Schema):
    id = fields.Int(dump_only=True)
    slug = fields.Str(validate=validate.Regexp(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", error="lowercase letters, digits and dashes only"))
    name = fields.Str(required=True, validate=validate.Length(min=2, max=120))
    type = fields.Str(load_default="club", validate=validate.OneOf(["club", "bootcamp", "school", "ngo", "program", "other"]))
    description = fields.Str(allow_none=True)
    logo_url = fields.Str(allow_none=True)
    visibility = fields.Str(load_default="public", validate=validate.OneOf(["public", "private"]))
    member_count = fields.Method("get_count", dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    _links = fields.Method("get_links", dump_only=True, data_key="_links")

    def get_count(self, c):
        return sum(1 for m in c.memberships if m.status == "verified")

    def get_links(self, c):
        return links.community_links(c)


class CommunityUpdateSchema(Schema):
    name = fields.Str(validate=validate.Length(min=2, max=120))
    type = fields.Str(validate=validate.OneOf(["club", "bootcamp", "school", "ngo", "program", "other"]))
    description = fields.Str(allow_none=True)
    logo_url = fields.Str(allow_none=True)
    visibility = fields.Str(validate=validate.OneOf(["public", "private"]))


class CohortSchema(Schema):
    id = fields.Int(dump_only=True)
    label = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    year = fields.Int(allow_none=True)


class CohortUpdateSchema(Schema):
    label = fields.Str(validate=validate.Length(min=1, max=80))
    year = fields.Int(allow_none=True)


class JoinSchema(Schema):
    invite_code = fields.Str(load_default=None)
    cohort_id = fields.Int(load_default=None)


class MemberSchema(Schema):
    user_id = fields.Int()
    role = fields.Str()
    status = fields.Str()
    joined_at = fields.DateTime()
    cohort = fields.Nested(CohortSchema, allow_none=True)
    vouch_count = fields.Method("get_vouches")
    user = fields.Nested(UserSchema(only=("id", "full_name", "avatar_url", "headline", "city", "country", "industry",
                                          "open_to_mentor", "skills")))
    _links = fields.Method("get_links", data_key="_links")

    def get_vouches(self, m):
        return len(m.vouches_received)

    def get_links(self, m):
        return links.member_links(m)


class MemberUpdateSchema(Schema):
    role = fields.Str(validate=validate.OneOf(["member", "admin", "owner"]))
    status = fields.Str(validate=validate.OneOf(["pending", "verified", "suspended"]))
    cohort_id = fields.Int(allow_none=True)


class MemberFilterArgs(PageArgs):
    q = fields.Str()
    cohort_id = fields.Int()
    skill = fields.Str()
    city = fields.Str()
    industry = fields.Str()
    status = fields.Str(validate=validate.OneOf(["pending", "verified", "suspended"]))


class InvitationSchema(Schema):
    id = fields.Int(dump_only=True)
    code = fields.Str(dump_only=True)
    max_uses = fields.Int(load_default=1, validate=validate.Range(min=1, max=1000))
    uses = fields.Int(dump_only=True)
    expires_at = fields.DateTime(allow_none=True)
    cohort_id = fields.Int(allow_none=True)


# ---------------- mentorship ----------------
class MentorSchema(Schema):
    user = fields.Nested(UserSchema(only=("id", "full_name", "avatar_url", "headline", "city", "industry", "skills")))
    score = fields.Int()
    breakdown = fields.Dict(keys=fields.Str(), values=fields.Int())
    why = fields.List(fields.Str())


class MentorshipCreateSchema(Schema):
    mentor_id = fields.Int(required=True)
    topic = fields.Str(required=True, validate=validate.Length(min=3, max=200))


class MentorshipUpdateSchema(Schema):
    status = fields.Str(required=True, validate=validate.OneOf(["accepted", "declined", "completed"]))


class MentorshipSchema(Schema):
    id = fields.Int(dump_only=True)
    community_slug = fields.Method("get_slug")
    mentor = fields.Nested(PublicUserSchema)
    mentee = fields.Nested(PublicUserSchema)
    topic = fields.Str()
    status = fields.Str()
    match_score = fields.Int()
    created_at = fields.DateTime()
    _links = fields.Method("get_links", data_key="_links")

    def get_slug(self, m):
        return m.community.slug

    def get_links(self, m):
        return links.mentorship_links(m)


# ---------------- opportunities ----------------
OPP_TYPES = ["job", "internship", "freelance"]


class OpportunitySchema(Schema):
    id = fields.Int(dump_only=True)
    type = fields.Str(load_default="job", validate=validate.OneOf(OPP_TYPES))
    title = fields.Str(required=True, validate=validate.Length(min=2, max=160))
    company = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    city = fields.Str(allow_none=True)
    remote = fields.Bool(load_default=False)
    description = fields.Str(allow_none=True)
    apply_url = fields.Url(allow_none=True)
    referral_available = fields.Bool(load_default=False)
    deadline = fields.Date(allow_none=True)
    poster = fields.Nested(PublicUserSchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    _links = fields.Method("get_links", dump_only=True, data_key="_links")

    def get_links(self, o):
        return links.opportunity_links(o)


class OpportunityUpdateSchema(Schema):
    type = fields.Str(validate=validate.OneOf(OPP_TYPES))
    title = fields.Str(validate=validate.Length(min=2, max=160))
    company = fields.Str(validate=validate.Length(min=1, max=120))
    city = fields.Str(allow_none=True)
    remote = fields.Bool()
    description = fields.Str(allow_none=True)
    apply_url = fields.Url(allow_none=True)
    referral_available = fields.Bool()
    deadline = fields.Date(allow_none=True)


class OpportunityFilterArgs(PageArgs):
    type = fields.Str(validate=validate.OneOf(OPP_TYPES))
    city = fields.Str()
    remote = fields.Bool()


# ---------------- events ----------------
class EventSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=2, max=160))
    description = fields.Str(allow_none=True)
    starts_at = fields.DateTime(required=True)
    ends_at = fields.DateTime(allow_none=True)
    location = fields.Str(allow_none=True)
    online_url = fields.Url(allow_none=True)
    going_count = fields.Method("get_going", dump_only=True)
    my_rsvp = fields.Method("get_mine", dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    _links = fields.Method("get_links", dump_only=True, data_key="_links")

    @validates_schema
    def check_dates(self, data, **kw):
        if data.get("ends_at") and data.get("starts_at") and data["ends_at"] < data["starts_at"]:
            raise ValidationError("ends_at must be after starts_at", "ends_at")

    def get_going(self, e):
        return sum(1 for r in e.rsvps if r.status == "going")

    def get_mine(self, e):
        from utils import optional_user_id
        uid = optional_user_id()
        return next((r.status for r in e.rsvps if r.user_id == uid), None) if uid else None

    def get_links(self, e):
        return links.event_links(e)


class EventUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=2, max=160))
    description = fields.Str(allow_none=True)
    starts_at = fields.DateTime()
    ends_at = fields.DateTime(allow_none=True)
    location = fields.Str(allow_none=True)
    online_url = fields.Url(allow_none=True)


class RsvpSchema(Schema):
    status = fields.Str(load_default="going", validate=validate.OneOf(["going", "maybe"]))


# ---------------- developer platform ----------------
SCOPES = ["read:opportunities", "read:events"]


class ApiKeyCreateSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    scopes = fields.List(fields.Str(validate=validate.OneOf(SCOPES)), load_default=SCOPES)


class ApiKeySchema(Schema):
    id = fields.Int()
    name = fields.Str()
    prefix = fields.Str()
    scopes = fields.Method("get_scopes")
    last_used_at = fields.DateTime(allow_none=True)
    revoked = fields.Bool()
    created_at = fields.DateTime()
    key = fields.Str(dump_only=True)   # only present in the response that creates the key

    def get_scopes(self, k):
        return k.scopes.split(",")


class WebhookCreateSchema(Schema):
    url = fields.Url(required=True, schemes={"http", "https"}, require_tld=False)
    events = fields.List(fields.Str(validate=validate.OneOf(["member.verified", "opportunity.created", "event.created"])),
                        required=True, validate=validate.Length(min=1))


class WebhookSchema(Schema):
    id = fields.Int()
    url = fields.Str()
    events = fields.Method("get_events")
    active = fields.Bool()
    secret = fields.Str()
    created_at = fields.DateTime()

    def get_events(self, w):
        return w.events.split(",")
