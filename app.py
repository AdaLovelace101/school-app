from flask import Flask, render_template, redirect, url_for, flash, abort, request
from flask_login import (LoginManager, UserMixin, login_user, logout_user,
                         login_required, current_user)
from flask_wtf import CSRFProtect
from functools import wraps
from argon2 import PasswordHasher
import psycopg
from forms import LoginForm, CreateUserForm
import config
import db
import auth
import policy
import logging

logging.basicConfig(
    filename="auth.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("auth")
ph = PasswordHasher()

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY
csrf = CSRFProtect(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"        # where to send people who aren't logged in


class User(UserMixin):
    def __init__(self, user_id, role):
        self.id = user_id
        self.role = role


@login_manager.user_loader
def load_user(user_id):
    conn = db.get_connection("auth")
    with conn.cursor() as cur:
        cur.execute("SELECT user_id, role FROM users WHERE user_id = %s AND is_active",
                    (user_id,))
        row = cur.fetchone()
    conn.close()
    return User(row[0], row[1]) if row else None


def role_required(*roles):
    def wrapper(view):
        @wraps(view)
        def checked(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return checked
    return wrapper


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():                       # runs validators + CSRF check
        person = auth.check_login(form.username.data, form.password.data)
        if person:
            log.info("login success user=%s", form.username.data)
            login_user(User(person["id"], person["role"]))
            return redirect(url_for("home"))
        log.warning("login failed user=%s", form.username.data)
        flash("Invalid username or password.")
    return render_template("login.html", form=form)


@app.route("/")
@login_required
def home():
    return render_template("home.html", role=current_user.role)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/users")
@login_required
@role_required("tech")
def users():
    conn = db.get_connection("tech")
    with conn.cursor() as cur:
        cur.execute("SELECT user_id, username, display_name, role, is_active "
                    "FROM users ORDER BY user_id")
        rows = cur.fetchall()
    conn.close()
    return render_template("users.html", rows=rows)


@app.route("/users/<int:user_id>/deactivate", methods=["POST"])
@login_required
@role_required("tech")
def deactivate_user(user_id):
    if str(user_id) == str(current_user.id):
        abort(400)                       # tech can't deactivate their own account
    conn = db.get_connection("tech")
    with conn.cursor() as cur:
        cur.execute("UPDATE users SET is_active = FALSE WHERE user_id = %s",
                    (user_id,))
    conn.commit()
    conn.close()
    log.info("user %s deactivated by user %s", user_id, current_user.id)
    return redirect(url_for("users"))


@app.route("/users/new", methods=["GET", "POST"])
@login_required
@role_required("tech")
def new_user():
    form = CreateUserForm()
    if form.validate_on_submit():
        problem = policy.check_password_policy(form.password.data, form.username.data)
        if problem:
            flash(problem)
        else:
            conn = db.get_connection("tech")
            created = False
            try:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO users (username, display_name, email, role) "
                                "VALUES (%s, %s, %s, %s) RETURNING user_id",
                                (form.username.data, form.display_name.data,
                                 form.email.data, form.role.data))
                    new_id = cur.fetchone()[0]
                    cur.execute("INSERT INTO credentials (user_id, password_hash) "
                                "VALUES (%s, %s)",
                                (new_id, ph.hash(form.password.data)))
                conn.commit()
                created = True
            except psycopg.errors.UniqueViolation:
                conn.rollback()
                flash("That username or email is already in use.")
            finally:
                conn.close()
            if created:
                log.info("user %s created by user %s", new_id, current_user.id)
                return redirect(url_for("users"))
    return render_template("new_user.html", form=form)


@app.route("/my-grades")
@login_required
@role_required("student")
def my_grades():
    conn = db.get_connection("student")
    with conn.cursor() as cur:
        cur.execute("SELECT c.course_name, g.letter_grade "
                    "FROM grades g JOIN courses c ON c.course_id = g.course_id "
                    "WHERE g.student_id = %s ORDER BY c.course_name",
                    (current_user.id,))
        rows = cur.fetchall()
    conn.close()
    return render_template("my_grades.html", rows=rows)


@app.route("/my-notes")
@login_required
@role_required("student")
def my_notes():
    conn = db.get_connection("student")
    with conn.cursor() as cur:
        cur.execute("SELECT note, created_at FROM counselor_notes "
                    "WHERE student_id = %s AND visible_to_student "
                    "ORDER BY created_at DESC",
                    (current_user.id,))
        rows = cur.fetchall()
    conn.close()
    return render_template("my_notes.html", rows=rows)


VALID_GRADES = ["A", "B", "C", "D", "F"]


@app.route("/my-courses")
@login_required
@role_required("professor")
def my_courses():
    conn = db.get_connection("professor")
    with conn.cursor() as cur:
        cur.execute("SELECT g.grade_id, u.display_name, c.course_name, g.letter_grade "
                    "FROM grades g "
                    "JOIN courses c ON c.course_id = g.course_id "
                    "JOIN users u ON u.user_id = g.student_id "
                    "WHERE c.professor_id = %s ORDER BY c.course_name, u.display_name",
                    (current_user.id,))
        rows = cur.fetchall()
    conn.close()
    return render_template("my_courses.html", rows=rows, grades=VALID_GRADES)


@app.route("/grades/<int:grade_id>", methods=["POST"])
@login_required
@role_required("professor")
def set_grade(grade_id):
    letter = request.form.get("letter_grade", "")
    if letter not in VALID_GRADES:
        abort(400)
    conn = db.get_connection("professor")
    with conn.cursor() as cur:
        cur.execute("UPDATE grades SET letter_grade = %s "
                    "WHERE grade_id = %s AND course_id IN "
                    "(SELECT course_id FROM courses WHERE professor_id = %s)",
                    (letter, grade_id, current_user.id))
        changed = cur.rowcount
    conn.commit()
    conn.close()
    if changed == 0:
        abort(404)                       # not this professor's grade
    log.info("grade %s set by professor %s", grade_id, current_user.id)
    return redirect(url_for("my_courses"))


@app.route("/notes")
@login_required
@role_required("counselor")
def notes():
    q = request.args.get("q", "").strip()[:50]
    students, note_rows = [], []
    if q:
        conn = db.get_connection("counselor")
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, display_name FROM users "
                        "WHERE role = 'student' AND display_name ILIKE %s "
                        "ORDER BY display_name", ("%" + q + "%",))
            students = cur.fetchall()
            ids = [s[0] for s in students]
            if ids:
                cur.execute("SELECT student_id, note, created_at, visible_to_student "
                            "FROM counselor_notes WHERE student_id = ANY(%s) "
                            "ORDER BY created_at DESC", (ids,))
                note_rows = cur.fetchall()
        conn.close()
    return render_template("notes.html", q=q, students=students, note_rows=note_rows)


@app.route("/notes/add", methods=["POST"])
@login_required
@role_required("counselor")
def add_note():
    try:
        student_id = int(request.form.get("student_id", ""))
    except ValueError:
        abort(400)
    text = request.form.get("note", "").strip()
    if not 1 <= len(text) <= 1000:
        abort(400)
    visible = request.form.get("visible") == "on"
    conn = db.get_connection("counselor")
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM users WHERE user_id = %s AND role = 'student'",
                    (student_id,))
        if cur.fetchone() is None:
            conn.close()
            abort(404)
        cur.execute("INSERT INTO counselor_notes "
                    "(student_id, counselor_id, note, visible_to_student) "
                    "VALUES (%s, %s, %s, %s)",
                    (student_id, current_user.id, text, visible))
    conn.commit()
    conn.close()
    log.info("note added for student %s by counselor %s", student_id, current_user.id)
    return redirect(url_for("notes"))


@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
def client_error(error):
    return render_template("error.html", message="That request could not be completed."), error.code


@app.errorhandler(500)
def server_error(error):
    log.exception("unhandled server error")
    return render_template("error.html", message="Something went wrong. Please try again."), 500


if __name__ == "__main__":
    app.run()