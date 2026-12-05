from ..extensions import db


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120))
    grants = db.Column(db.JSON)                          # skills added to the profile when every lesson is complete
    lessons = db.relationship("Lesson", backref="course", order_by="Lesson.position")


class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"))
    position = db.Column(db.Integer, default=0)
    title = db.Column(db.String(160))
    body = db.Column(db.Text)
    simple = db.Column(db.Text)                          # shown when the user prefers simple language
    question = db.Column(db.String(200))
    options = db.Column(db.JSON)
    answer = db.Column(db.Integer)
    explain = db.Column(db.Text)


class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    lesson_id = db.Column(db.Integer, db.ForeignKey("lesson.id"))
