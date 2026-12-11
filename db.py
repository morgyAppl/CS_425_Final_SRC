import os
import psycopg2
from psycopg2 import OperationalError
##import pandas as pd  # pyright: ignore[reportMissingModuleSource] ##commented out for testing purposed because error occured "no module named 'pandas' "
from dotenv import load_dotenv
import getpass

load_dotenv() # Loads the variables from your .env file

def get_connection():
    return psycopg2.connect(
    dbname=os.getenv("PGDATABASE"),
    user=os.getenv("PGUSER"),
    password=os.getenv("PGPASSWORD"),
    host=os.getenv("PGHOST"),
    port=os.getenv("PGPORT")
    )

# Helper to run SELECT queries and return a nice table 
def run_query(query, params=None):
    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

# Helper to run INSERT, UPDATE, DELETE queries
def execute_query(query, params=None):
    conn = None
    cur = None
   
    try:
        conn = get_connection()
        cur = conn.cursor()
           
        cur.execute(query, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Database error: {e}")
        raise
    finally:
        cur.close()
        conn.close()