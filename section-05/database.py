"""Part B: reusable synchronous PostgreSQL connection factory."""
import os

import psycopg
from psycopg.rows import dict_row


def get_connection():
    # No connection is created until this function is called.
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("Set DB_PASSWORD in your terminal before running the app.")

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "fastapi"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
        row_factory=dict_row,
        connect_timeout=5,
    )
