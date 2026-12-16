from db import db


class StudentModel(db.Model):
    __tablename__ = "students"
    __table_args__ = (db.UniqueConstraint("fname", "lname"),)

    id = db.Column(db.Integer, primary_key=True)
    fname = db.Column(db.String(20), nullable=False)
    lname = db.Column(db.String(20), nullable=False)

    # lazy="dynamic": returns a query object instead of a pre-loaded list
    # cascade="all, delete": deleting a student also deletes their reports
    reports = db.relationship(
        "ReportModel", back_populates="student", lazy="dynamic", cascade="all, delete"
    )