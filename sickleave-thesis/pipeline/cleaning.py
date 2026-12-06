
from pathlib import Path
from pipeline.db_connection import get_connection

# Root directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

# SQL file containing all cleaning queries
SQL_FILE = BASE_DIR / "sql" / "clean_sick_leave.sql"


def run_cleaning():

    # Check whether SQL file exists
    if not SQL_FILE.exists():
        raise FileNotFoundError(
            f"SQL file not found: {SQL_FILE}"
        )

    # Read SQL file
    sql_query = SQL_FILE.read_text(encoding="utf-8")

    # Connect to DuckDB
    conn = get_connection()

    try:
        print("Starting data cleaning...")

        # Make table creation and insertion atomic
        conn.execute("BEGIN TRANSACTION")

        try:
            # Execute SQL cleaning queries
            conn.execute(sql_query)
            conn.execute("COMMIT")

        except Exception:
            conn.execute("ROLLBACK")
            raise

        # Check cleaned records
        total_rows = conn.execute("""
            SELECT COUNT(*)
            FROM cleaned_sick_leave
        """).fetchone()[0]

        print("Data cleaning completed successfully!")
        print(f"Total cleaned records: {total_rows}")

    finally:
        conn.close()


if __name__ == "__main__":
    run_cleaning()
