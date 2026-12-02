from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField
from wtforms.validators import DataRequired, Length, Email, Regexp

class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=50)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=10, max=128)])

class CreateUserForm(FlaskForm):
    username = StringField("Username", validators=[
        DataRequired(), Length(min=3, max=50),
        Regexp(r"^[A-Za-z0-9_.-]+$", message="Letters, numbers, . _ - only.")])
    display_name = StringField("Display name", validators=[DataRequired(), Length(max=100)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    role = SelectField("Role", choices=[("student", "Student"), ("professor", "Professor"),
                                        ("counselor", "Counselor"), ("tech", "Tech")])
    password = PasswordField("Password", validators=[DataRequired(), Length(max=128)])