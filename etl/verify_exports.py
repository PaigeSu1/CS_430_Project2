
from pathlib import Path
import csv

# Locate the project folder.
ROOT = Path(__file__).resolve().parent.parent
EXPORTS = ROOT / "exports"

# Expected column and data row counts.
EXPECTED = {
    "export_manifest.csv": (25, 1359944),
    "object_properties_export.csv": (14, 12736),
    "scene_links_export.csv": (9, 0),
    "grasp_validity_export.csv": (10, 6799720),
    "ingest_runs_export.csv": (13, None),
    "grasp_configurations_export.csv": (16, 4079832)
}

all_passed = True

print("=" * 60)
print("TEAM 3 BODEX EXPORT VERIFICATION")
print("=" * 60)

for filename, expected in EXPECTED.items():

    expected_columns, expected_rows = expected

    path = EXPORTS / filename

    print("\nChecking:", filename)

    if not path.is_file():

        print("FAIL: File is missing.")

        all_passed = False

        continue

    incorrect_rows = 0
    row_count = 0

    with path.open(
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.reader(file)

        header = next(reader, [])

        actual_columns = len(header)

        for row in reader:

            row_count += 1

            if len(row) != expected_columns:

                incorrect_rows += 1

    columns_passed = (
        actual_columns == expected_columns
    )

    rows_passed = (
        expected_rows is None
        or row_count == expected_rows
    )

    file_passed = (
        columns_passed
        and rows_passed
        and incorrect_rows == 0
        and (
            filename != "ingest_runs_export.csv"
            or row_count > 0
        )
    )

    print("Expected columns:", expected_columns)
    print("Actual columns:", actual_columns)

    print("Expected rows:", expected_rows)
    print("Actual rows:", row_count)

    print("Malformed rows:", incorrect_rows)

    print("Header:", header)

    print(
        "Result:",
        "PASS" if file_passed else "FAIL"
    )

    if not file_passed:

        all_passed = False

print("\n" + "=" * 60)

if all_passed:

    print("All six exports passed structural verification.")

else:

    print("One or more exports failed verification.")

    raise SystemExit(1)
