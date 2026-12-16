from extensions import db
from models.user import utcnow


class Mentorship(db.Model):
    __tablename__ = "mentorships"
    id = db.Column(db.Integer, primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id"), nullable=False, index=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    mentee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    topic = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="requested")   # requested|accepted|declined|completed
    match_score = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    community = db.relationship("Community", back_populates="mentorships")
    mentor = db.relationship("User", foreign_keys=[mentor_id])
    mentee = db.relationship("User", foreign_keys=[mentee_id])


class Opportunity(db.Model):
    __tablename__ = "opportunities"
    id = db.Column(db.Integer, primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id"), nullable=False, index=True)
    poster_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    type = db.Column(db.String(20), nullable=False, default="job")   # job | internship | freelance
    title = db.Column(db.String(160), nullable=False)
    company = db.Column(db.String(120), nullable=False)
    city = db.Column(db.String(80))
    remote = db.Column(db.Boolean, default=False, nullable=False)
    description = db.Column(db.Text)
    apply_url = db.Column(db.String(500))
    referral_available = db.Column(db.Boolean, default=False, nullable=False)
    deadline = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    community = db.relationship("Community", back_populates="opportunities")
    poster = db.relationship("User")


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id"), nullable=False, index=True)
    creator_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text)
    starts_at = db.Column(db.DateTime, nullable=False)
    ends_at = db.Column(db.DateTime)
    location = db.Column(db.String(200))
    online_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    community = db.relationship("Community", back_populates="events")
    rsvps = db.relationship("RSVP", back_populates="event", cascade="all, delete-orphan")


class RSVP(db.Model):
    __tablename__ = "rsvps"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="going")   # going | maybe
    event = db.relationship("Event", back_populates="rsvps")
    user = db.relationship("User")
    __table_args__ = (db.UniqueConstraint("event_id", "user_id"),)
