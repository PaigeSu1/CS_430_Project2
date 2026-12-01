
from pathlib import Path
from export_data import EXPORT_QUERIES

# Locate the main project directory.
ROOT = Path(__file__).resolve().parent.parent

# Locate the SQL folder.
SQL = ROOT / "sql"

SQL.mkdir(exist_ok=True)

# Create the required export SQL file.
output = SQL / "export_queries.sql"

with output.open("w", encoding="utf-8") as file:

    file.write("USE cs430_team3;\n\n")

    file.write(
        "-- QUERY H: Required research exports\n\n"
    )

    for number, (filename, query) in enumerate(
        EXPORT_QUERIES.items(),
        start=1
    ):

        file.write(
            "-- ==================================\n"
        )

        file.write(
            f"-- Export {number}: {filename}\n"
        )

        file.write(
            "-- ==================================\n\n"
        )

        file.write(
            query.strip().rstrip(";") + ";\n\n"
        )

        print("Generated SQL for:", filename)

print("\nExport SQL generation completed.")
print("Output:", output)