import sqlite3
from sqlite3 import Connection

from config import DATABASE_PATH, SCHEMA_PATH


def get_connection() -> Connection:
    """
    Create and return a SQLite database connection.

    The row_factory setting allows rows to be accessed by column name,
    for example row["title"] instead of row[1].
    """
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables() -> None:
    """
    Create the database tables using the SQL commands from sql/schema.sql.
    """
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = file.read()

    with get_connection() as connection:
        connection.executescript(schema)
        connection.commit()
