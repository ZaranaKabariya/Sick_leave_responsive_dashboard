from pathlib import Path
import duckdb

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DB_PATH = BASE_DIR / "data" / "processed" / "thesis.duckdb"


def get_connection():

    # Create directory if it doesn't exist
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to DuckDB
    connection = duckdb.connect(str(DB_PATH))

    print("Successfully connected to DuckDB!")

    return connection


if __name__ == "__main__":

    conn = get_connection()

    print("Database location:", DB_PATH)

    conn.close()