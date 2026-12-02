from flask import Flask, render_template, redirect, url_for, flash
from flask_login import (LoginManager, UserMixin, login_user, logout_user,
                         login_required, current_user)
from flask_wtf import CSRFProtect
from forms import LoginForm
import config
import db
import auth
import logging

logging.basicConfig(
    filename="auth.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("auth")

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


if __name__ == "__main__":
    app.run()