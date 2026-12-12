
import os
import psycopg2
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    required = ["PGDATABASE", "PGUSER", "PGPASSWORD", "PGHOST", "PGPORT"]
    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise RuntimeError(
            "Missing .env settings: " + ", ".join(missing)
        )

    return psycopg2.connect(
        dbname=os.getenv("PGDATABASE"),
        user=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST"),
        port=os.getenv("PGPORT")
    )


def run_query(query, params=None):
    conn = None

    try:
        conn = get_connection()
        df = pd.read_sql_query(query, conn, params=params)
        return df

    finally:
        if conn is not None:
            conn.close()


def execute_query(query, params=None):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(query, params)

        affected_rows = cur.rowcount
        conn.commit()

        return affected_rows

    except Exception:
        if conn is not None:
            conn.rollback()
        raise

    finally:
        if cur is not None:
            cur.close()

        if conn is not None:
            conn.close()
