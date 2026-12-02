from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import db

ph = PasswordHasher()

def check_login(username, password):
    conn = db.get_connection("auth")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT m.user_id, m.role, m.is_active, c.password_hash "
            "FROM users m JOIN credentials c ON c.user_id = m.user_id "
            "WHERE m.username = %s",
            (username,),
        )
        row = cur.fetchone()
    conn.close()

    if row is None:
        return None                      # unknown username
    user_id, role, is_active, stored_hash = row
    try:
        ph.verify(stored_hash, password)
    except VerifyMismatchError:
        return None                      # wrong password
    if not is_active:
        return None
    return {"id": user_id, "role": role}