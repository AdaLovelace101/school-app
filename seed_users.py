import db
from argon2 import PasswordHasher

USERS = [
    ("student1",   "Sam Rivera",      "sam.rivera@example.com",    "student",
     "maple-orbit-lantern-quartz"),
    ("student2",   "Alex Chen",       "alex.chen@example.com",     "student",
     "copper-meadow-river-falcon"),
    ("professor1", "Dr. Jordan Park", "jordan.park@example.com",   "professor",
     "cedar-thunder-pebble-nova"),
    ("counselor1", "Casey Morgan",    "casey.morgan@example.com",  "counselor",
     "harbor-ember-willow-prism"),
    ("tech1",      "Taylor Brooks",   "taylor.brooks@example.com", "tech",
     "granite-saffron-echo-tundra"),
]

ph = PasswordHasher()                       # creates the hasher
conn = db.get_connection("tech")            # connects as app_tech
with conn.cursor() as cur:                  # a cursor runs SQL commands
    for username, display_name, email, role, password in USERS:
        cur.execute(
            "INSERT INTO users (username, display_name, email, role) "
            "VALUES (%s, %s, %s, %s) RETURNING user_id",
            (username, display_name, email, role),
        )
        new_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO credentials (user_id, password_hash) VALUES (%s, %s)",
            (new_id, ph.hash(password)),
        )
conn.commit()                               # save the changes
conn.close()                                # disconnect