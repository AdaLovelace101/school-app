-- Sample courses, taught by professor1 (user_id 3)
INSERT INTO courses (course_name, professor_id) VALUES
    ('Intro to Cybersecurity', 3),
    ('Database Systems', 3);

-- Enrollments and grades for the two students (user_id 1 and 2)
INSERT INTO grades (student_id, course_id, letter_grade) VALUES
    (1, 1, 'A'),
    (1, 2, 'B'),
    (2, 1, 'B'),
    (2, 2, 'F');