from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from db import db
from models import StudentModel
from schemas import StudentSchema


#blp = Blueprint("Students", "students", description="Operations on students")
blp = Blueprint("students", "resources.student",
                description="Operations on students")

@blp.route("/student/<string:student_id>")
class Student(MethodView):
    @blp.response(200, StudentSchema)
    def get(self, student_id):
        student = StudentModel.query.get_or_404(student_id)
        return student

    def delete(self, student_id):
        student = StudentModel.query.get_or_404(student_id)
        db.session.delete(student)
        db.session.commit()
        return {"message": "Student deleted"}, 200


@blp.route("/student")
class StudentList(MethodView):
    @blp.response(200, StudentSchema(many=True))
    def get(self):
        return StudentModel.query.all()

    @blp.arguments(StudentSchema)
    @blp.response(201, StudentSchema)
    def post(self, student_data):
        student = StudentModel(**student_data)
        try:
            db.session.add(student)
            db.session.commit()
        except IntegrityError:
            abort(
                400,
                message="A student with that name already exists.",
            )
        except SQLAlchemyError:
            abort(500, message="An error occurred creating the student.")

        return student