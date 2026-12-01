import os
from dotenv import load_dotenv

load_dotenv()                      

REQUIRED = ["DB_HOST", "DB_PORT", "DB_NAME"]                 

missing = [name for name in REQUIRED if not os.getenv(name)]
if missing:
    raise SystemExit("Missing required settings: " + ", ".join(missing))