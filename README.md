# School Records App

A role-based school records web app built for INCS-445. Students, professors, counselors and tech support each see only what their job needs, enforced in the application and again in the database. Built with Python (Flask) and PostgreSQL.

## Requirements

- Python 3.14
- PostgreSQL 18.7 (SQLite is not used)
- Git

## Setup

### 1. Get the code
```
git clone https://github.com/AdaLovelace101/school-app.git
cd school-app
```

### 2. Create a virtual environment and install packages
Windows (PowerShell):
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Mac/Linux:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Your prompt should start with `(.venv)`. Activate it again in every new terminal.

### 3. Create the settings file
Copy `.env.example` to `.env` (Windows: `Copy-Item .env.example .env`, Mac/Linux: `cp .env.example .env`) and replace each placeholder.

| Variable | Meaning |
|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME` | Where PostgreSQL runs, and the database name (`localhost`, `5432`, `school_app`) |
| `DB_STUDENT_PASSWORD`, `DB_PROFESSOR_PASSWORD`, `DB_COUNSELOR_PASSWORD`, `DB_TECH_PASSWORD`, `DB_AUTH_PASSWORD` | Passwords for the five limited database accounts. Choose your own. |
| `FLASK_SECRET_KEY` | Optional. If it's left out, a random key is generated at startup, so sessions end when the app restarts. |

`.env` is ignored by Git and must never be committed.

### 4. Create the database
```
psql -U postgres -c "CREATE DATABASE school_app;"
```
The `postgres` admin account is used only for setup. The app never uses it.

### 5. Run the setup scripts, in this order
First load `.env` into your terminal, because `roles.sql` reads the account passwords from the environment.

Windows (PowerShell):
```
Get-Content .env | Where-Object { $_ -match '=' -and $_ -notmatch '^#' } | ForEach-Object { $n,$v = $_ -split '=',2; Set-Item "env:$n" $v }
```
Mac/Linux:
```
set -a; source .env; set +a
```
Then:
```
psql -U postgres -d school_app -f db/schema.sql
psql -U postgres -d school_app -f db/roles.sql
python seed_users.py
psql -U postgres -d school_app -f db/sample_data.sql
```
Run each script once, in this order: tables, then accounts and permissions, then users, then sample courses and grades.

### 6. Start the app
```
python app.py
```
Open http://127.0.0.1:5000/login.

## Demo accounts

These are fictional accounts for testing.

| Username | Password | Role |
|---|---|---|
| `student1` | `maple-orbit-lantern-quartz` | Student |
| `student2` | `copper-meadow-river-falcon` | Student |
| `professor1` | `cedar-thunder-pebble-nova` | Professor |
| `counselor1` | `harbor-ember-willow-prism` | Counselor |
| `tech1` | `granite-saffron-echo-tundra` | Tech support |

## What each role can do

| Role | Can do |
|---|---|
| Student | View their own grades and counselor notes that were shared with them |
| Professor | View grades for their own courses and enter letter grades |
| Counselor | Search students by name, read notes, add notes, view grades (read only) |
| Tech support | List users, create users, deactivate accounts. Cannot see grades or notes. |

The full table-by-table permissions are in `db/permissions_matrix.csv`.

## Security design

- **Two layers of access control.** The app checks the user's role on the server for every protected page, and each role connects to PostgreSQL through its own limited account (`app_student`, `app_professor`, `app_counselor`, `app_tech`, `app_auth`). None has admin, create, or drop rights.
- **Least privilege and segregation of duties.** Professors write grades, but counselors can only read them. Tech can reset passwords but cannot read password hashes, grades, or notes. Password hashes live in a separate `credentials` table.
- **SQL injection prevention.** Every query that uses user input is parameterized.
- **Passwords.** Stored only as Argon2 hashes. Login returns the same message for an unknown user and a wrong password.
- **Input validation and output encoding.** Forms and request values are validated on the server. Templates escape output automatically.
- **CSRF protection** on all forms that change data.
- **Safe errors.** Users see generic error pages. Details go to `auth.log`.
- **Logging.** Successful and failed logins, and account changes, are logged. Passwords are never logged.
- **No secrets in the repo.** Passwords and keys come from `.env`, and the GitHub Actions workflow reads its database password from a repository secret.

## Password policy

Aligned with NIST SP 800-63B: at least 10 and at most 128 characters, no commonly used passwords, and no username inside the password. Complexity rules and forced periodic changes are intentionally not used.

## Notes

- If `FLASK_SECRET_KEY` isn't set, sessions end when the app restarts.
- `auth.log` is created when the app first runs.
- A GitHub Actions workflow (`.github/workflows/db-setup.yml`) builds the database from the setup scripts on a clean PostgreSQL server.

## Troubleshooting

- **`psql` is not recognized:** add PostgreSQL's `bin` folder to your PATH (for example `C:\Program Files\PostgreSQL\18\bin`).
- **"Missing required settings":** a variable is missing from `.env`.
- **"password authentication failed" for an `app_` account:** the password in `.env` doesn't match the one `roles.sql` used. Reload `.env` and reset the password with `ALTER ROLE`.
##Screenshots
Tech view: can add and revoke accounts.
![Tech view](screenshots/Tech Manage screen.png)

