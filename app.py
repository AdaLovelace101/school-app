from flask import Flask
from flask_login import LoginManager, UserMixin
import config
import db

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
if __name__ == "__main__":
    app.run()