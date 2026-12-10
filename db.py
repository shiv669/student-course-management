import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from flask import g

load_dotenv()

def connect_db():
    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row
    )

    return conn

def get_db():
    if "db" not in g:
        g.db = connect_db()

    return g.db

def close_db(error=None):
    conn = g.pop("db", None)

    if conn is not None:
        conn.close()