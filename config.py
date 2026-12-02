import os
import secrets
from dotenv import load_dotenv

load_dotenv()

REQUIRED = [
    "DB_HOST", "DB_PORT", "DB_NAME",
    "DB_STUDENT_PASSWORD",
    "DB_PROFESSOR_PASSWORD",
    "DB_COUNSELOR_PASSWORD",
    "DB_TECH_PASSWORD",
    "DB_AUTH_PASSWORD",
]

missing = [name for name in REQUIRED if not os.getenv(name)]
if missing:
    raise SystemExit("Missing required settings: " + ", ".join(missing))

SECRET_KEY = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)