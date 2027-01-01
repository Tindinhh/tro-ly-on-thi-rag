import psycopg
from psycopg.types.json import Jsonb

URL = "postgresql://postgres:onthi123@127.0.0.1:5433/onthi"

def connect():
    conn = psycopg.connect(URL)
    conn.execute("""CREATE TABLE IF NOT EXISTS wrong_questions (
        id SERIAL PRIMARY KEY, question TEXT UNIQUE, data JSONB)""")
    return conn

def save_wrong(items):
    with connect() as conn:
        for q in items:
            conn.execute(
                "INSERT INTO wrong_questions (question, data) VALUES (%s, %s) "
                "ON CONFLICT (question) DO NOTHING", (q["question"], Jsonb(q)))

def get_wrong():
    with connect() as conn:
        return conn.execute("SELECT id, data FROM wrong_questions").fetchall()

def delete_wrong(qid):
    with connect() as conn:
        conn.execute("DELETE FROM wrong_questions WHERE id = %s", (qid,))