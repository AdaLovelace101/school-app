from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from flask_login import login_user
from forms import LoginForm
from flask import Flask
from flask_login import LoginManager, UserMixin
import config
import db
import auth

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY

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



@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():                       # runs your validators + CSRF check
        person = auth.check_login(form.username.data, form.password.data)
        if person:
            login_user(User(person["id"], person["role"]))
            return redirect(url_for("home"))
        flash("Invalid username or password.")          # same message for every failure
    return render_template("login.html", form=form)


@app.route("/")
@login_required
def home():
    return "You are logged in as a " + current_user.role

if __name__ == "__main__":
    app.run()