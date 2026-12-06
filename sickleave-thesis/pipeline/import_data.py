from pathlib import Path
from hashlib import sha256
import re

import yaml

from pipeline.db_connection import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
CONFIG_PATH = BASE_DIR / "config" / "datasets.yaml"


def calculate_hash(file_path):

    hasher = sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            hasher.update(chunk)

    return hasher.hexdigest()


def import_datasets():

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    conn = get_connection()

    try:
        # Track imported datasets
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dataset_metadata (
                dataset_name VARCHAR PRIMARY KEY,
                file_hash VARCHAR,
                imported_at TIMESTAMP
            )
        """)

        for dataset_name, dataset in config["datasets"].items():

            file_name = dataset["file"]
            table_name = dataset["raw_table"]

            # Validate SQL table name
            if not re.fullmatch(
                r"[a-z][a-z0-9_]*",
                table_name
            ):
                raise ValueError(
                    f"Invalid table name: {table_name}"
                )

            csv_path = (RAW_DIR / file_name).resolve()

            if not csv_path.is_relative_to(RAW_DIR.resolve()):
                raise ValueError(
                    "CSV path must be inside data/raw"
                )

            if not csv_path.is_file():
                raise FileNotFoundError(
                    f"CSV not found: {csv_path}"
                )

            # Calculate current CSV fingerprint
            current_hash = calculate_hash(csv_path)

            # Check previous import
            previous = conn.execute("""
                SELECT file_hash
                FROM dataset_metadata
                WHERE dataset_name = ?
            """, [dataset_name]).fetchone()

            # Check whether the raw table exists
            table_exists = conn.execute("""
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_schema = 'main'
                  AND table_name = ?
            """, [table_name]).fetchone()[0] > 0

            # Skip unchanged dataset
            if (
                previous is not None
                and previous[0] == current_hash
                and table_exists
            ):
                print(
                    f"{dataset_name}: unchanged, skipping import."
                )
                continue

            print(f"Importing dataset: {dataset_name}")

            # Import CSV
            conn.execute("BEGIN TRANSACTION")

            try:
                conn.execute(f"""
                    CREATE OR REPLACE TABLE {table_name} AS
                    SELECT *
                    FROM read_csv_auto(
                        ?,
                        header = true,
                        all_varchar = true
                    )
                """, [str(csv_path)])

                # Update import metadata
                conn.execute("""
                    INSERT INTO dataset_metadata
                        (dataset_name, file_hash, imported_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT (dataset_name)
                    DO UPDATE SET
                        file_hash = EXCLUDED.file_hash,
                        imported_at = EXCLUDED.imported_at
                """, [dataset_name, current_hash])

                conn.execute("COMMIT")

            except Exception:
                conn.execute("ROLLBACK")
                raise

            total_rows = conn.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            print(
                f"{dataset_name}: imported {total_rows} rows."
            )

    finally:
        conn.close()


if __name__ == "__main__":
    import_datasets()