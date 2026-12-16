from db import db


class ReportModel(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), unique=False, nullable=False)
    type = db.Column(db.String(20), unique=False, nullable=False)

    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id"), unique=False, nullable=False
    )
    student = db.relationship("StudentModel", back_populates="reports")