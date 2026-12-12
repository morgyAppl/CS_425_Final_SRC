import os
import psycopg2
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("PGDATABASE"),
        user=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST"),
        port=os.getenv("PGPORT")
    )


# Helper to run SELECT queries and return a DataFrame
def run_query(query, params=None):
    conn = None

    try:
        conn = get_connection()
        df = pd.read_sql_query(query, conn, params=params)
        return df

    finally:
        if conn:
            conn.close()


# Helper to run INSERT, UPDATE, DELETE queries
def execute_query(query, params=None):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(query, params)
        conn.commit()

        return cur.rowcount

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
