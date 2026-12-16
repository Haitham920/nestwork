from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ReportModel
from schemas import ReportSchema, ReportUpdateSchema

#blp = Blueprint("Reports", "Reports", description="Operations on Reports")
blp = Blueprint("reports", "resources.report",
                description="Operations on reports")


@blp.route("/report/<string:report_id>")
class Report(MethodView):
    @blp.response(200, ReportSchema)
    def get(self, report_id):
        report = ReportModel.query.get_or_404(report_id)
        return report

    def delete(self, report_id):
        report = ReportModel.query.get_or_404(report_id)
        db.session.delete(report)
        db.session.commit()
        return {"message": "Report deleted."}

    @blp.arguments(ReportUpdateSchema)
    @blp.response(200, ReportSchema)
    def put(self, report_data, report_id):
        report = ReportModel.query.get(report_id)

        if report:
            report.title = report_data["title"]
            report.type = report_data["type"]
        else:
            report = ReportModel(id=report_id, **report_data)

        db.session.add(report)
        db.session.commit()

        return report


@blp.route("/report")
class ReportList(MethodView):
    @blp.response(200, ReportSchema(many=True))
    def get(self):
        return ReportModel.query.all()

    @blp.arguments(ReportSchema)
    @blp.response(201, ReportSchema)
    def post(self, report_data):
        report = ReportModel(**report_data)

        try:
            db.session.add(report)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while inserting the report.")

        return report