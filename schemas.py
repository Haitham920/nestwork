from marshmallow import Schema, fields

#Plain schemas define the basic attributes of each entity.
class PlainReportSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    type = fields.Str(required=True)

# Understanding dump_only
# It means that the id is generated or managed by the database and should not be provided by the client when creating a report.


class PlainStudentSchema(Schema):
    id = fields.Int(dump_only=True)
    fname = fields.Str(required=True)
    lname = fields.Str(required=True)


#Relational Schemas inherit from the plain schemas and add relationship fields.
class ReportSchema(PlainReportSchema):
    student_id = fields.Int(required=True, load_only=True)
    student = fields.Nested(PlainStudentSchema(), dump_only=True)

#Notice that ReportSchema inherits from PlainReportSchema.
#It then introduces two additional fields.

#This is where Marshmallow's nested serialization becomes useful.
#Instead of returning only the student's ID, you can return the student's information.

class ReportUpdateSchema(Schema):
    title = fields.Str()
    type = fields.Str()


class StudentSchema(PlainStudentSchema):
    items = fields.List(fields.Nested(PlainReportSchema()), dump_only=True)