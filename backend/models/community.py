from extensions import db
from models.user import utcnow

ROLES = ("member", "admin", "owner")
ROLE_RANK = {"member": 1, "admin": 2, "owner": 3}


class Community(db.Model):
    __tablename__ = "communities"
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(30), nullable=False, default="club")
    description = db.Column(db.Text)
    logo_url = db.Column(db.String(500))
    visibility = db.Column(db.String(10), nullable=False, default="public")   # public | private
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    memberships = db.relationship("Membership", back_populates="community", cascade="all, delete-orphan")
    cohorts = db.relationship("Cohort", back_populates="community", cascade="all, delete-orphan")
    invitations = db.relationship("Invitation", back_populates="community", cascade="all, delete-orphan")
    opportunities = db.relationship("Opportunity", back_populates="community", cascade="all, delete-orphan")
    events = db.relationship("Event", back_populates="community", cascade="all, delete-orphan")
    mentorships = db.relationship("Mentorship", back_populates="community", cascade="all, delete-orphan")
    api_keys = db.relationship("ApiKey", back_populates="community", cascade="all, delete-orphan")
    webhooks = db.relationship("Webhook", back_populates="community", cascade="all, delete-orphan")


class Cohort(db.Model):
    __tablename__ = "cohorts"
    id = db.Column(db.Integer, primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id"), nullable=False, index=True)
    label = db.Column(db.String(80), nullable=False)
    year = db.Column(db.Integer)
    community = db.relationship("Community", back_populates="cohorts")


class Membership(db.Model):
    """User N—N Community. The role lives here, so it is per community."""
    __tablename__ = "memberships"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id"), nullable=False, index=True)
    cohort_id = db.Column(db.Integer, db.ForeignKey("cohorts.id"))
    role = db.Column(db.String(10), nullable=False, default="member")
    status = db.Column(db.String(10), nullable=False, default="pending")   # pending | verified | suspended
    joined_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="memberships")
    community = db.relationship("Community", back_populates="memberships")
    cohort = db.relationship("Cohort")
    vouches_received = db.relationship("Vouch", foreign_keys="Vouch.candidate_id", back_populates="candidate",
                                       cascade="all, delete-orphan")
    __table_args__ = (db.UniqueConstraint("user_id", "community_id"),)

    @property
    def is_verified(self):
        return self.status == "verified"

    def has_role(self, minimum):
        return self.is_verified and ROLE_RANK[self.role] >= ROLE_RANK[minimum]


class Invitation(db.Model):
    __tablename__ = "invitations"
    id = db.Column(db.Integer, primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id"), nullable=False, index=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    max_uses = db.Column(db.Integer, nullable=False, default=1)
    uses = db.Column(db.Integer, nullable=False, default=0)
    expires_at = db.Column(db.DateTime)
    cohort_id = db.Column(db.Integer, db.ForeignKey("cohorts.id"))
    community = db.relationship("Community", back_populates="invitations")

    @property
    def usable(self):
        return self.uses < self.max_uses and (self.expires_at is None or self.expires_at > utcnow())


class Vouch(db.Model):
    __tablename__ = "vouches"
    id = db.Column(db.Integer, primary_key=True)
    voucher_id = db.Column(db.Integer, db.ForeignKey("memberships.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("memberships.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    voucher = db.relationship("Membership", foreign_keys=[voucher_id])
    candidate = db.relationship("Membership", foreign_keys=[candidate_id], back_populates="vouches_received")
    __table_args__ = (db.UniqueConstraint("voucher_id", "candidate_id"),)
