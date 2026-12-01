#This is the middleman between the front facing and back facing app
import os
import psycopg
import config                      # runs the settings check first

ALLOWED = ["student", "professor", "counselor", "tech", "auth"]

def get_connection(account):
    if account not in ALLOWED:
        raise ValueError("Unknown account")
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user="app_" + account,
        password=os.getenv("DB_" + account.upper() + "_PASSWORD"),
    )