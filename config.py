import os

BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

DATABASE_NAME: str = "library.db"
DATABASE_PATH: str = os.path.join(BASE_DIR, DATABASE_NAME)

SQL_FOLDER: str = os.path.join(BASE_DIR, "sql")
SCHEMA_PATH: str = os.path.join(SQL_FOLDER, "schema.sql")

SECRET_KEY: str = os.environ.get("SECRET_KEY", "library-management-dev-key")
DEBUG: bool = os.environ.get("DEBUG", "True").lower() == "true"
