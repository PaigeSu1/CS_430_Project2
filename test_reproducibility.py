
"""
CS430 Team 3 BODex
Reproducibility Readiness Test

Checks whether the project has the necessary files,
dependencies, source references, and database access.

Does not modify the database or download the dataset.
"""

from pathlib import Path
from datetime import datetime
from getpass import getpass
import hashlib
import shutil
import urllib.request
import ast
import sys

ROOT = Path(__file__).resolve().parent

RESULTS = ROOT / "test_results"
RESULTS.mkdir(exist_ok=True)

LOG = RESULTS / "reproducibility_readiness.txt"

passed = 0
failed = 0
warnings = 0


def log(message):

    print(message)

    with LOG.open("a", encoding="utf-8") as file:
        file.write(message + "\n")


def check(name, result):

    global passed, failed

    if result:
        passed += 1
        log(f"PASS: {name}")

    else:
        failed += 1
        log(f"FAIL: {name}")


def warning(message):

    global warnings

    warnings += 1
    log(f"WARNING: {message}")


LOG.write_text("", encoding="utf-8")

log("=" * 55)
log("TEAM 3 BODEX REPRODUCIBILITY READINESS TEST")
log("=" * 55)

log(f"Date: {datetime.now()}")
log(f"Python version: {sys.version}")


# 1. Check required project files.

log("\n1. REQUIRED PROJECT FILES")

required_files = [
    "README.md",
    "requirements.txt",
    "team_3.csv",
    "rebuild_project.py",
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

    check(filename, (ROOT / filename).is_file())


# 2. Check Python syntax.

log("\n2. PYTHON SYNTAX")

for filename in required_files:

    if filename.endswith(".py"):

        path = ROOT / filename

        try:

            ast.parse(
                path.read_text(encoding="utf-8-sig")
            )

            check(filename, True)

        except Exception as error:

            check(filename, False)
            log(str(error))


# 3. Check dependencies.

log("\n3. PYTHON DEPENDENCIES")

try:

    import numpy

    check("NumPy installed", True)
    log(f"NumPy version: {numpy.__version__}")

except ImportError:

    check("NumPy installed", False)


try:

    import mysql.connector

    check("MySQL Connector installed", True)

    log(
        "Connector version: "
        + mysql.connector.__version__
    )

except ImportError:

    check("MySQL Connector installed", False)


# 4. Verify original allocation.

log("\n4. ORIGINAL ALLOCATION CHECKSUM")

expected_hash = (
    "a4d34edc739f60a208d8b65ef6f8686d11"
    "cbb8e607e00d3245a2edacb06d4ab8"
)

try:

    actual_hash = hashlib.sha256(
        (ROOT / "team_3.csv").read_bytes()
    ).hexdigest()

    check(
        "Original instructor allocation unchanged",
        actual_hash == expected_hash
    )

    log(f"Actual SHA256: {actual_hash}")

except Exception as error:

    check("Allocation checksum", False)
    log(str(error))


# 5. Check source download references.

log("\n5. SOURCE ARCHIVE ACCESSIBILITY")

try:

    from prepare_team3_v2 import ARCHIVES, BASE_URL

    for filename, metadata in ARCHIVES.items():

        expected_size = metadata[0]
        source_folder = metadata[2]

        url = BASE_URL + source_folder + filename

        log(f"Checking: {filename}")

        try:

            request = urllib.request.Request(
                url,
                method="HEAD"
            )

            with urllib.request.urlopen(
                request,
                timeout=30
            ) as response:

                check(
                    filename + " accessible",
                    response.status == 200
                )

                log(
                    f"Expected bytes: {expected_size}"
                )

        except Exception as error:

            warning(
                f"Could not verify {filename}: {error}"
            )

except Exception as error:

    check("Source archive configuration", False)
    log(str(error))


# 6. Check MySQL server connectivity.

log("\n6. MYSQL SERVER CONNECTIVITY")

try:

    username = input(
        "MySQL username [root]: "
    ).strip() or "root"

    password = getpass("MySQL password: ")

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user=username,
        password=password
    )

    cursor = connection.cursor()

    cursor.execute("SELECT VERSION()")

    version = cursor.fetchone()[0]

    check("MySQL server connection", True)

    log(f"MySQL version: {version}")

    cursor.close()
    connection.close()

except Exception as error:

    check("MySQL server connection", False)
    log(str(error))


# 7. Check available disk space.

log("\n7. AVAILABLE DISK SPACE")

free_gb = shutil.disk_usage(ROOT).free / (1024 ** 3)

log(f"Available disk space: {free_gb:.2f} GiB")

if free_gb >= 30:

    check("Project storage estimate", True)

else:

    warning(
        "Less than 30 GiB available. "
        "Full rebuild not attempted."
    )


# 8. Final summary.

log("\n" + "=" * 55)
log("REPRODUCIBILITY READINESS SUMMARY")
log("=" * 55)

log(f"Passed checks: {passed}")
log(f"Failed checks: {failed}")
log(f"Warnings: {warnings}")

if failed == 0:

    log("READINESS CHECKS: PASS")

else:

    log("READINESS CHECKS: REVIEW REQUIRED")

log(
    "Full database reconstruction: NOT EXECUTED"
)

log(
    "This test does not establish successful "
    "end-to-end reproduction."
)

log(f"Results saved to: {LOG}")

sys.exit(1 if failed else 0)
