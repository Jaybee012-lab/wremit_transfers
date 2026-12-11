import os

import psycopg
from psycopg.rows import dict_row


def connect():
    """New connection. Used in a `with` block: commits on success, rolls back on error."""
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ.get("DB_PASSWORD", ""),
        connect_timeout=3,
        row_factory=dict_row,  # rows come back as dictionaries
    )
