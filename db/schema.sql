CREATE TABLE users (
    user_id      SERIAL PRIMARY KEY,
    username     VARCHAR(50)  NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    email        VARCHAR(255) NOT NULL UNIQUE,
    role         VARCHAR(20)  NOT NULL
                 CHECK (role IN ('student', 'professor', 'counselor', 'tech')),
    is_active    BOOLEAN      NOT NULL DEFAULT TRUE
);
CREATE TABLE credentials (
    user_id       INTEGER PRIMARY KEY REFERENCES users(user_id),
    password_hash VARCHAR(255) NOT NULL
);
CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL,
    professor_id  INTEGER NOT NULL REFERENCES users(user_id) 
    
);
CREATE TABLE grades (
    grade_id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES users(user_id),
    course_id INTEGER NOT NULL REFERENCES courses(course_id),
    letter_grade VARCHAR(2) CHECK (letter_grade IN ('A','B','C','D','F')),
    UNIQUE (student_id, course_id)
);
CREATE TABLE counselor_notes(
    note_id SERIAL PRIMARY KEY,
    note TEXT NOT NULL,
    student_id INTEGER NOT NULL REFERENCES users(user_id),
    counselor_id INTEGER NOT NULL REFERENCES users(user_id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    visible_to_student BOOLEAN NOT NULL DEFAULT FALSE
);