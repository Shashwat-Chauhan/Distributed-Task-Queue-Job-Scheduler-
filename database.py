# database.py
# Handles PostgreSQL connection using psycopg2

import psycopg2

def get_db_connection():
    return psycopg2.connect(
        host="db",
        database="jobs",
        user="postgres",
        password="postgres"
    )