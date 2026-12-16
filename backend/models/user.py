from datetime import datetime, timezone

from extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    avatar_url = db.Column(db.String(500))
    headline = db.Column(db.String(160))
    city = db.Column(db.String(80))
    country = db.Column(db.String(80))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    industry = db.Column(db.String(80))
    open_to_mentor = db.Column(db.Boolean, default=False, nullable=False)
    totp_secret_enc = db.Column(db.Text)          # encrypted at rest (Fernet)
    two_factor_enabled = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    identities = db.relationship("OAuthIdentity", back_populates="user", cascade="all, delete-orphan")
    backup_codes = db.relationship("BackupCode", back_populates="user", cascade="all, delete-orphan")
    experiences = db.relationship("Experience", back_populates="user", cascade="all, delete-orphan",
                                  order_by="Experience.start_date.desc()")
    skill_links = db.relationship("UserSkill", back_populates="user", cascade="all, delete-orphan")
    memberships = db.relationship("Membership", back_populates="user", cascade="all, delete-orphan")

    def skills(self, kind="has"):
        return sorted(l.skill.name for l in self.skill_links if l.kind == kind)


class OAuthIdentity(db.Model):
    __tablename__ = "oauth_identities"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    provider = db.Column(db.String(30), nullable=False)
    subject = db.Column(db.String(255), nullable=False)
    user = db.relationship("User", back_populates="identities")
    __table_args__ = (db.UniqueConstraint("provider", "subject"),)


class BackupCode(db.Model):
    __tablename__ = "backup_codes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    code_hash = db.Column(db.String(64), nullable=False)
    used_at = db.Column(db.DateTime)
    user = db.relationship("User", back_populates="backup_codes")


class RefreshToken(db.Model):
    __tablename__ = "refresh_tokens"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    token_hash = db.Column(db.String(64), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    revoked = db.Column(db.Boolean, default=False, nullable=False)


class AuthTicket(db.Model):
    """One-time ticket handed to the frontend after Google login (so tokens never travel in a URL)."""
    __tablename__ = "auth_tickets"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    ticket_hash = db.Column(db.String(64), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)


class Experience(db.Model):
    __tablename__ = "experiences"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    organization = db.Column(db.String(120), nullable=False)
    city = db.Column(db.String(80))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    user = db.relationship("User", back_populates="experiences")


class Skill(db.Model):
    __tablename__ = "skills"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)


class UserSkill(db.Model):
    __tablename__ = "user_skills"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    kind = db.Column(db.String(10), nullable=False, default="has")   # has | wants
    user = db.relationship("User", back_populates="skill_links")
    skill = db.relationship("Skill")
    __table_args__ = (db.UniqueConstraint("user_id", "skill_id", "kind"),)
