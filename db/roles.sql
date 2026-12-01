\getenv student_pw   DB_STUDENT_PASSWORD
\getenv professor_pw DB_PROFESSOR_PASSWORD
\getenv counselor_pw DB_COUNSELOR_PASSWORD
\getenv tech_pw      DB_TECH_PASSWORD
\getenv auth_pw      DB_AUTH_PASSWORD

-- Student permissions
CREATE ROLE app_student LOGIN PASSWORD :'student_pw';
...
-- Student permissions
CREATE ROLE app_student LOGIN PASSWORD :'student_pw';
GRANT SELECT ON users TO app_student;
GRANT SELECT ON courses TO app_student;
GRANT SELECT ON grades TO app_student;
GRANT SELECT ON counselor_notes TO app_student;

-- Professor permissions
CREATE ROLE app_professor LOGIN PASSWORD :'professor_pw';
GRANT SELECT ON users TO app_professor;
GRANT SELECT ON courses TO app_professor;
GRANT SELECT ON grades TO app_professor;
GRANT UPDATE (letter_grade) ON grades TO app_professor;

-- Counselor permissions
CREATE ROLE app_counselor LOGIN PASSWORD :'counselor_pw';
GRANT SELECT ON users TO app_counselor;
GRANT SELECT ON courses TO app_counselor;
GRANT SELECT ON grades TO app_counselor;
GRANT SELECT, INSERT ON counselor_notes TO app_counselor;
GRANT USAGE ON SEQUENCE counselor_notes_note_id_seq TO app_counselor;

-- Tech permissions
CREATE ROLE app_tech LOGIN PASSWORD :'tech_pw';
GRANT SELECT, INSERT, UPDATE ON users TO app_tech;
GRANT USAGE ON SEQUENCE users_user_id_seq TO app_tech;
GRANT INSERT ON credentials TO app_tech;
GRANT UPDATE (password_hash) ON credentials TO app_tech;
GRANT SELECT (user_id) ON credentials TO app_tech;

-- Auth permissions (login checks only)
CREATE ROLE app_auth LOGIN PASSWORD :'auth_pw';
GRANT SELECT ON users TO app_auth;
GRANT SELECT (user_id, password_hash) ON credentials TO app_auth;