
"""
CS 430 Final Project - Team 3 BODex
Automated Project Rebuild

Recreates the database and research exports using
the original BODex source data and existing project scripts.

Run from a fresh environment and empty database.
"""

from pathlib import Path
from getpass import getpass
from datetime import datetime
import subprocess
import sys
import shutil
import urllib.request
import csv
import hashlib

import mysql.connector

# Reuse the original source preparation information.
from prepare_team3_v2 import (
    ARCHIVES,
    BASE_URL,
    ALLOCATION_SHA256,
    sha256_file
)


# ==================================================
# 1. PROJECT SETTINGS
# ==================================================

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
EXPORTS = ROOT / "exports"

DATABASE = "cs430_team3"

DOCS.mkdir(exist_ok=True)
EXPORTS.mkdir(exist_ok=True)

LOG = DOCS / "reproduction_results.txt"


# ==================================================
# 2. REPRODUCTION LOGGING
# ==================================================

def log(message):
    """Display and save rebuilding progress."""

    timestamp = datetime.now().isoformat(
        timespec="seconds"
    )

    entry = f"[{timestamp}] {message}"

    print(entry, flush=True)

    with LOG.open("a", encoding="utf-8") as file:
        file.write(entry + "\n")


# ==================================================
# 3. CHECK REQUIRED PROJECT FILES
# ==================================================

def check_project_files():

    log("Checking required project files.")

    required_files = [
        "team_3.csv",
        "requirements.txt",
        "prepare_team3_v2.py",
        "check_data.py",
        "schema/schema.sql",
        "schema/seed_reference_data.sql",
        "schema/verified_evaluation_limits.sql",
        "schema/check_schema.sql",
        "etl/db_connection.py",
        "etl/import_bodex.py",
        "etl/validation_checks.py",
        "etl/export_data.py",
        "etl/verify_exports.py",
        "sql/views.sql",
        "sql/queries.sql",
        "sql/validate_database.sql"
    ]

    for filename in required_files:

        path = ROOT / filename

        if not path.is_file():
            raise FileNotFoundError(
                f"Required file missing: {filename}"
            )

        log(f"Found: {filename}")

    # Verify the original instructor allocation.
    allocation_hash = sha256_file(
        ROOT / "team_3.csv"
    )

    if allocation_hash != ALLOCATION_SHA256:
        raise ValueError(
            "team_3.csv does not match the original "
            "instructor allocation."
        )

    log("Allocation checksum: PASS")

    free_space = shutil.disk_usage(ROOT).free
    free_gb = free_space / (1024 ** 3)

    log(f"Available disk space: {free_gb:.2f} GiB")
    log(f"Python version: {sys.version}")

    if free_gb < 20:
        log(
            "WARNING: Less than 20 GiB available. "
            "Check database and export storage."
        )

        answer = input("Continue anyway? [y/N]: ")

        if answer.lower() != "y":
            raise RuntimeError("Insufficient storage.")


# ==================================================
# 4. DOWNLOAD AND VERIFY ORIGINAL SOURCE ARCHIVES
# ==================================================

def download_sources():

    log("Checking original BODex source archives.")

    for filename, metadata in ARCHIVES.items():

        expected_size = metadata[0]
        expected_hash = metadata[1]
        source_folder = metadata[2]

        path = ROOT / filename

        # Reuse an archive only when it matches.
        if path.exists():

            if (
                path.stat().st_size == expected_size
                and sha256_file(path) == expected_hash
            ):
                log(f"{filename}: Already verified")
                continue

            raise ValueError(
                f"Existing archive is invalid: {filename}. "
                "Move it out of the project and retry."
            )

        url = BASE_URL + source_folder + filename

        temporary_path = ROOT / (filename + ".part")

        log(f"Downloading {filename}")
        log(f"Source: {url}")

        try:
            with urllib.request.urlopen(
                url, timeout=120
            ) as response:

                with temporary_path.open("wb") as file:

                    shutil.copyfileobj(
                        response,
                        file,
                        length=1024 * 1024
                    )

            # Check size and checksum before using it.
            actual_size = temporary_path.stat().st_size
            actual_hash = sha256_file(temporary_path)

            if actual_size != expected_size:
                raise ValueError(
                    f"Incorrect archive size: {filename}"
                )

            if actual_hash != expected_hash:
                raise ValueError(
                    f"SHA-256 mismatch: {filename}"
                )

            temporary_path.replace(path)

            log(f"{filename}: SHA-256 PASS")
            log(f"SHA-256: {actual_hash}")

        finally:
            temporary_path.unlink(missing_ok=True)

    log("All four original archives verified.")


# ==================================================
# 5. EXECUTE EXISTING PYTHON PROGRAMS
# ==================================================

def run_python(filename, *arguments):

    log(f"Running {filename}")

    command = [
        sys.executable,
        str(ROOT / filename),
        *arguments
    ]

    # Inherit the terminal so scripts can securely
    # prompt for MySQL credentials.
    result = subprocess.run(
        command,
        cwd=ROOT
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{filename} failed with exit code "
            f"{result.returncode}"
        )

    log(f"{filename}: Completed successfully")


# ==================================================
# 6. CONNECT TO MYSQL SERVER
# ==================================================

def connect_to_server():

    username = input(
        "MySQL username [root]: "
    ).strip()

    if not username:
        username = "root"

    password = getpass("MySQL password: ")

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user=username,
        password=password,
        autocommit=False
    )

    log("Successfully connected to MySQL Server.")
    log(f"MySQL version: {connection.get_server_info()}")

    return connection


# ==================================================
# 7. PROTECT EXISTING DATABASES
# ==================================================

def check_empty_database(connection):

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = %s
        """, (DATABASE,))

        table_count = cursor.fetchone()[0]

        if table_count > 0:

            raise RuntimeError(
                f"{DATABASE} already contains tables. "
                "Rebuild stopped to protect existing data. "
                "Use a fresh MySQL environment."
            )

        log("Fresh database environment: PASS")

    finally:
        cursor.close()


# ==================================================
# 8. EXECUTE SQL SCRIPT FILES
# ==================================================

def run_sql(connection, filename):

    path = ROOT / filename

    log(f"Executing {filename}")

    sql_text = path.read_text(encoding="utf-8-sig")

    cursor = connection.cursor()

    try:
        # mysql-connector-python 9.2+ supports
        # multiple statements in one execute call.
        cursor.execute(sql_text)

        while True:

            if cursor.with_rows:

                columns = cursor.column_names
                log("Columns: " + ", ".join(columns))

                # Stream results rather than loading
                # all rows into memory.
                row_count = 0

                while True:

                    rows = cursor.fetchmany(1000)

                    if not rows:
                        break

                    for row in rows:

                        if row_count < 20:
                            log(str(row))

                        row_count += 1

                log(f"Result rows: {row_count}")

            if not cursor.nextset():
                break

        connection.commit()

        log(f"{filename}: Completed successfully")

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()


# ==================================================
# 9. CREATE DATABASE AND REFERENCE TABLES
# ==================================================

def create_database(connection):

    log("Creating database and reference tables.")

    scripts = [
        "schema/schema.sql",
        "schema/seed_reference_data.sql",
        "schema/verified_evaluation_limits.sql",
        "schema/check_schema.sql"
    ]

    for filename in scripts:
        run_sql(connection, filename)

    log("Database setup completed.")


# ==================================================
# 10. VERIFY FINAL DATABASE COUNTS
# ==================================================

def verify_database(connection):

    log("Verifying final database record counts.")

    expected_counts = {
        "objects": 796,
        "asset_files": 13532,
        "split_assignments": 796,
        "object_physical_properties": 12736,
        "grasps": 1359944,
        "grasp_configurations": 4079832,
        "grasp_metrics": 1359944,
        "grasp_validity_flags": 6799720,
        "scenes": 0,
        "scene_objects": 0,
        "observations": 0
    }

    cursor = connection.cursor()

    try:

        cursor.execute("USE cs430_team3")

        for table, expected in expected_counts.items():

            cursor.execute(
                f"SELECT COUNT(*) FROM `{table}`"
            )

            actual = cursor.fetchone()[0]

            if actual != expected:

                raise ValueError(
                    f"{table}: Expected {expected}, "
                    f"found {actual}"
                )

            log(f"{table}: {actual:,} records - PASS")

        # Verify all 20 base tables.
        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'cs430_team3'
              AND table_type = 'BASE TABLE'
        """)

        table_count = cursor.fetchone()[0]

        if table_count != 20:
            raise ValueError(
                f"Expected 20 tables, found {table_count}"
            )

        log("Database table count: 20 - PASS")

        # Verify both required database views.
        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.views
            WHERE table_schema = 'cs430_team3'
              AND table_name IN (
                  'v_grasp_details',
                  'v_validity_summary'
              )
        """)

        view_count = cursor.fetchone()[0]

        if view_count != 2:
            raise ValueError("Required views are missing.")

        log("Required database views: 2 - PASS")

        # Verify stored source checksums.
        cursor.execute("""
            SELECT COUNT(*)
            FROM asset_files
            WHERE sha256 IS NULL
               OR sha256 NOT REGEXP '^[0-9a-fA-F]{64}$'
        """)

        invalid_checksums = cursor.fetchone()[0]

        if invalid_checksums != 0:
            raise ValueError(
                "Missing or malformed source checksums."
            )

        log("Stored checksum format: PASS")

        # Record validity outcomes.
        cursor.execute("""
            SELECT check_code, passed, COUNT(*)
            FROM grasp_validity_flags
            GROUP BY check_code, passed
        """)

        for row in cursor.fetchall():
            log(f"Validity result: {row}")

        log("Database count verification completed.")

    finally:

        cursor.close()


# ==================================================
# 11. GENERATE EXPORT CHECKSUMS
# ==================================================

def generate_export_checksums():

    filenames = [
        "export_manifest.csv",
        "object_properties_export.csv",
        "scene_links_export.csv",
        "grasp_validity_export.csv",
        "ingest_runs_export.csv",
        "grasp_configurations_export.csv"
    ]

    output = DOCS / "EXPORT_SHA256SUMS.csv"

    with output.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "filename",
            "bytes",
            "sha256"
        ])

        for filename in filenames:

            path = EXPORTS / filename

            if not path.is_file():
                raise FileNotFoundError(filename)

            checksum = sha256_file(path)

            writer.writerow([
                filename,
                path.stat().st_size,
                checksum
            ])

            log(f"Export checksum recorded: {filename}")

    log("All six export checksums generated.")


# ==================================================
# 12. MAIN REBUILD PROGRAM
# ==================================================

def main():

    LOG.write_text("", encoding="utf-8")

    connection = None

    try:

        log("TEAM 3 BODEX PROJECT REBUILD STARTED")

        # Step 1: Check project requirements.
        check_project_files()

        # Step 2: Check MySQL availability.
        connection = connect_to_server()

        # Step 3: Protect existing databases.
        check_empty_database(connection)

        # Step 4: Download and verify sources.
        download_sources()

        # Step 5: Prepare assigned source data.
        run_python(
            "prepare_team3_v2.py",
            "--root",
            str(ROOT)
        )

        run_python("check_data.py")

        # Reconnect in case the download and
        # preparation exceeded the idle timeout.
        connection.close()
        connection = connect_to_server()

        check_empty_database(connection)

        # Step 6: Create database.
        create_database(connection)

        connection.close()
        connection = None

        # Step 7: Import all assigned grasp files.
        run_python("etl/import_bodex.py")

        # Step 8: Reconnect and create views.
        connection = connect_to_server()

        run_sql(connection, "sql/views.sql")

        # Step 9: Validate database.
        verify_database(connection)

        run_sql(
            connection,
            "sql/validate_database.sql"
        )

        connection.close()
        connection = None

        # Step 10: Generate and verify exports.
        run_python("etl/export_data.py")
        run_python("etl/verify_exports.py")

        # Step 11: Record export checksums.
        generate_export_checksums()

        log("AUTOMATED REBUILD COMPLETED SUCCESSFULLY")
        log("Manual research query review still required.")

    except (Exception, KeyboardInterrupt) as error:

        log(f"REBUILD FAILED OR INTERRUPTED: {error}")

        sys.exit(1)

    finally:

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
