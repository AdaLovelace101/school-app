COMMON_PASSWORDS = {
    "password", "password1", "123456", "12345678", "123456789", "1234567890",
    "qwerty", "qwertyuiop", "abc123", "letmein", "welcome", "admin", "iloveyou",
    "monkey", "dragon", "football", "baseball", "sunshine", "princess", "login",
    "passw0rd", "master", "hello123", "shadow", "superman", "trustno1",
    "changeme", "password123", "admin123", "welcome1",
}

MIN_LENGTH = 10
MAX_LENGTH = 128


def check_password_policy(password, username=""):
    """Return an error message, or None if the password is acceptable."""
    if len(password) < MIN_LENGTH:
        return "Password must be at least %d characters." % MIN_LENGTH
    if len(password) > MAX_LENGTH:
        return "Password must be at most %d characters." % MAX_LENGTH
    if password.lower() in COMMON_PASSWORDS:
        return "That password is too common."
    if username and username.lower() in password.lower():
        return "Password must not contain the username."
    return None