
# CS430 Final Project - Team 3
# Automated Database and Foreign Key Validation

import re
import time
import mysql.connector

from pathlib import Path
from getpass import getpass
from datetime import datetime


ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

DOCS.mkdir(exist_ok=True)

SQL_FILE = ROOT / "sql" / "validate_database.sql"

RESULTS = DOCS / "database_validation_results.txt"
FK_RESULTS = DOCS / "foreign_key_validation_results.txt"


# Connect to the original database
username = input("MySQL user [root]: ").strip() or "root"
password = getpass("MySQL password: ")


def connect():

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user=username,
        password=password,
        database="cs430_team3",
        connection_timeout=60,
        read_timeout=1800,
        write_timeout=600,
        autocommit=True
    )

    cursor = connection.cursor()

    cursor.execute("SET SESSION wait_timeout = 28800")
    cursor.execute("SET SESSION net_read_timeout = 600")
    cursor.execute("SET SESSION net_write_timeout = 600")
    cursor.execute("SET SESSION max_execution_time = 0")

    cursor.close()

    return connection


connection = connect()


# Print results and immediately save them
def log(message, output):

    print(message, flush=True)

    output.write(str(message) + "\n")
    output.flush()


# Execute one query at a time
def execute_query(query, title, output):

    global connection

    log("\n" + "=" * 60, output)
    log(title, output)
    log("=" * 60, output)

    start = time.time()
    cursor = None

    try:

        # Reconnect if the previous connection was lost
        connection.ping(
            reconnect=True,
            attempts=3,
            delay=2
        )

        cursor = connection.cursor()
        cursor.execute(query)

        rows = []

        if cursor.with_rows:

            headers = cursor.column_names
            rows = cursor.fetchall()

            log(" | ".join(headers), output)

            for row in rows:

                log(
                    " | ".join(str(value) for value in row),
                    output
                )

            log("Returned rows: " + str(len(rows)), output)

        elapsed = time.time() - start

        log("Execution: COMPLETED", output)
        log(f"Elapsed seconds: {elapsed:.2f}", output)

        return rows

    except mysql.connector.Error as error:

        log("Execution: ERROR", output)
        log(str(error), output)

        return None

    finally:

        if cursor is not None:

            try:
                cursor.close()
            except mysql.connector.Error:
                pass


# PART 1: Run existing database validation SQL

with RESULTS.open("w", encoding="utf-8") as output:

    log("TEAM 3 BODEX DATABASE VALIDATION", output)
    log(str(datetime.now()), output)

    execute_query(
        "SELECT DATABASE(), VERSION()",
        "Database Information",
        output
    )

    sql = SQL_FILE.read_text(encoding="utf-8-sig")

    # Remove SQL comment lines
    sql = re.sub(
        r"(?m)^\s*--.*$",
        "",
        sql
    )

    statements = [
        statement.strip()
        for statement in sql.split(";")
        if statement.strip()
    ]

    number = 0

    for statement in statements:

        # Database already selected during connection
        if statement.upper().startswith("USE "):
            continue

        number += 1

        execute_query(
            statement,
            f"VALIDATION {number}",
            output
        )

    log("\nDatabase validation execution finished.", output)
    log(f"Validation statements attempted: {number}", output)


# PART 2: Foreign key and orphan validation

with FK_RESULTS.open("w", encoding="utf-8") as output:

    log("TEAM 3 FOREIGN KEY VALIDATION", output)
    log(str(datetime.now()), output)

    enforcement = execute_query(
        "SELECT @@SESSION.foreign_key_checks",
        "Foreign Key Enforcement",
        output
    )

    relationships = execute_query(
        """
        SELECT
            TABLE_NAME,
            COLUMN_NAME,
            REFERENCED_TABLE_NAME,
            REFERENCED_COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = 'cs430_team3'
          AND REFERENCED_TABLE_NAME IS NOT NULL
        ORDER BY TABLE_NAME, COLUMN_NAME
        """,
        "Defined Foreign Key Relationships",
        output
    )

    total_orphans = 0
    successful_checks = 0
    failed_checks = 0

    if relationships:

        for child, column, parent, parent_column in relationships:

            query = f"""
                SELECT COUNT(*) AS orphan_count
                FROM `{child}` c
                LEFT JOIN `{parent}` p
                    ON c.`{column}` = p.`{parent_column}`
                WHERE c.`{column}` IS NOT NULL
                  AND p.`{parent_column}` IS NULL
            """

            result = execute_query(
                query,
                f"{child}.{column} -> {parent}.{parent_column}",
                output
            )

            if result is None or not result:

                failed_checks += 1

            else:

                total_orphans += int(result[0][0])
                successful_checks += 1

    log("\nFOREIGN KEY VALIDATION SUMMARY", output)

    log(
        f"Relationships found: {len(relationships or [])}",
        output
    )

    log(
        f"Successful checks: {successful_checks}",
        output
    )

    log(
        f"Execution errors: {failed_checks}",
        output
    )

    log(
        f"Total detected orphan references: {total_orphans}",
        output
    )

    if (
        relationships
        and enforcement == [(1,)]
        and successful_checks == len(relationships)
        and failed_checks == 0
        and total_orphans == 0
    ):

        log("Overall result: PASS", output)

    else:

        log("Overall result: FAIL OR INCOMPLETE", output)


connection.close()

print("\nValidation finished.")
print("Database results:", RESULTS)
print("Foreign key results:", FK_RESULTS)
