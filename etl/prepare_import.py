#import in the complete Dataset


from pathlib import Path
import argparse
import csv
import hashlib
import numpy as np
import json
import uuid

from db_connection import connect_to_database
from validation_checks import validate_grasp


# ==================================================
# SECTION 1: PROJECT FILE LOCATIONS
# ==================================================

# Locate the main project folder.
ROOT = Path(__file__).resolve().parent.parent

# Locate the original research data.
DATA = ROOT / "data"

# Locate the Team 3 allocation CSV.
ALLOCATION = ROOT / "team_3.csv"




# ==================================================
# SECTION 9: INGEST RUN MANAGEMENT
# ==================================================

def create_ingest_run(cursor):

    # Generate a unique identifier for this import.
    run_id = str(uuid.uuid4())

    # Retrieve the installed MySQL version.
    cursor.execute("SELECT VERSION()")
    mysql_version = cursor.fetchone()[0]

    # Register the import operation.
    cursor.execute("""
        INSERT INTO ingest_runs (
            ingest_run_id,
            script_name,
            script_version,
            started_at_utc,
            mysql_version
        )
        VALUES (
            %s, %s, %s, UTC_TIMESTAMP(6), %s
        )
    """, (
        run_id,
        "import_bodex.py",
        "1.0",
        mysql_version
    ))

    return run_id


def finish_ingest_run(
    cursor,
    run_id,
    parsed,
    loaded,
    rejected,
    summary
):

    cursor.execute("""
        UPDATE ingest_runs
        SET
            finished_at_utc = UTC_TIMESTAMP(6),
            rows_parsed = %s,
            rows_loaded = %s,
            rows_rejected = %s,
            validation_summary = %s
        WHERE ingest_run_id = %s
    """, (
        parsed,
        loaded,
        rejected,
        json.dumps(summary),
        run_id
    ))


# ==================================================
# SECTION 10: SOURCE ASSET REGISTRATION
# ==================================================

def register_asset(
    cursor,
    source_reference,
    source_path,
    asset_kind,
    run_id
):

    # Preserve the original archive member path.
    relative_path = source_reference.split(
        "::", 1
    )[-1]

    checksum = calculate_sha256(source_path)

    file_size = source_path.stat().st_size

    storage_path = source_path.relative_to(
        ROOT
    ).as_posix()

    # Check whether the asset is already registered.
    cursor.execute("""
        SELECT asset_id, sha256
        FROM asset_files
        WHERE dataset_code = %s
          AND source_file_relpath = %s
    """, (
        "bodex",
        relative_path
    ))

    existing = cursor.fetchone()

    if existing is not None:

        asset_id, existing_checksum = existing

        if existing_checksum != checksum:
            raise ValueError(
                f"Source checksum changed: "
                f"{relative_path}"
            )

        return asset_id

    # Register a new source asset.
    cursor.execute("""
        INSERT INTO asset_files (
            dataset_code,
            source_file_relpath,
            asset_kind,
            original_location,
            storage_relpath,
            sha256,
            bytes,
            access_status,
            ingest_run_id
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s
        )
    """, (
        "bodex",
        relative_path,
        asset_kind,
        source_reference,
        storage_path,
        checksum,
        file_size,
        "available",
        run_id
    ))

    return cursor.lastrowid


# ==================================================
# SECTION 11: OBJECT REGISTRATION
# ==================================================

def register_object(
    cursor,
    row,
    mesh_asset_id,
    run_id
):

    source_object_id = row["source_object_id"]

    # Check whether the object already exists.
    cursor.execute("""
        SELECT object_id
        FROM objects
        WHERE dataset_code = %s
          AND source_object_id = %s
    """, (
        "bodex",
        source_object_id
    ))

    existing = cursor.fetchone()

    if existing is not None:
        return existing[0]

    # Insert a new research object.
    cursor.execute("""
        INSERT INTO objects (
            dataset_code,
            source_object_id,
            category,
            mesh_asset_id,
            object_scale,
            object_frame,
            ingest_run_id
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s
        )
    """, (
        "bodex",
        source_object_id,
        row["category"],
        mesh_asset_id,
        None,
        "object",
        run_id
    ))

    return cursor.lastrowid


# ==================================================
# SECTION 12: SPLIT ASSIGNMENTS
# ==================================================

def register_split(cursor, object_id, row, run_id):

    cursor.execute("""
        SELECT
            split,
            split_origin,
            source_official_split
        FROM split_assignments
        WHERE object_id = %s
    """, (object_id,))

    existing = cursor.fetchone()

    expected = (
        row["split"],
        row["split_origin"],
        row["source_official_split"]
    )

    if existing is not None:

        if existing != expected:
            raise ValueError(
                "Conflicting object split assignment."
            )

        return

    cursor.execute("""
        INSERT INTO split_assignments (
            object_id,
            split,
            split_origin,
            source_official_split,
            ingest_run_id
        )
        VALUES (%s, %s, %s, %s, %s)
    """, (
        object_id,
        row["split"],
        row["split_origin"],
        row["source_official_split"],
        run_id
    ))


# ==================================================
# SECTION 2: COMMAND-LINE ARGUMENTS
# ==================================================

def get_arguments():

    parser = argparse.ArgumentParser(
        description="Team 3 BODex ETL Importer"
    )

    # Allow testing with a limited number of files.
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Number of source files to process."
    )

    # Allow testing with one complete object.
    parser.add_argument(
        "--object",
        type=str,
        default=None,
        help="Specific source object ID."
    )

    return parser.parse_args()


# ==================================================
# SECTION 3: READ THE TEAM 3 ALLOCATION
# ==================================================

def read_allocation():

    if not ALLOCATION.is_file():

        raise FileNotFoundError(
            f"Allocation file not found: {ALLOCATION}"
        )

    with ALLOCATION.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        rows = list(reader)

    return rows


# ==================================================
# SECTION 4: SELECT FILES FOR PROCESSING
# ==================================================

def select_files(rows, arguments):

    selected = rows

    # Select a specific object when requested.
    if arguments.object is not None:

        selected = [
            row for row in selected
            if row["source_object_id"]
            == arguments.object
        ]

    # Limit the number of source files.
    if arguments.limit is not None:

        if arguments.limit <= 0:

            raise ValueError(
                "File limit must be positive."
            )

        selected = selected[:arguments.limit]

    if not selected:

        raise ValueError(
            "No source files were selected."
        )

    return selected


# ==================================================
# SECTION 5: LOCATE THE ORIGINAL SOURCE FILE
# ==================================================

def get_source_path(row):

    # Remove the original archive name.
    relative_path = row["source_file"].split(
        "::", 1
    )[-1]

    # Locate the extracted research file.
    source_path = DATA / relative_path

    if not source_path.is_file():

        raise FileNotFoundError(
            f"Missing source file: {source_path}"
        )

    return source_path


# ==================================================
# SECTION 6: CALCULATE THE FILE CHECKSUM
# ==================================================

def calculate_sha256(path):

    checksum = hashlib.sha256()

    with path.open("rb") as file:

        while True:

            block = file.read(1024 * 1024)

            if not block:
                break

            checksum.update(block)

    return checksum.hexdigest()


# ==================================================
# SECTION 7: READ AND VERIFY GRASP DATA
# ==================================================

def read_grasp_data(source_path, row):

    # Load the trusted course research file.
    record = np.load(
        source_path,
        allow_pickle=True
    ).item()

    # Extract the three configuration stages.
    pregrasp = np.asarray(
        record["pregrasp_qpos"]
    )

    grasp = np.asarray(
        record["grasp_qpos"]
    )

    squeeze = np.asarray(
        record["squeeze_qpos"]
    )

    # Determine the expected number of columns.
    if "bodex_shadow" in row["source_file"]:

        expected_width = 29

    else:

        expected_width = 23

    # Verify the dimensions of all three stages.
    for name, values in [
        ("pregrasp", pregrasp),
        ("grasp", grasp),
        ("squeeze", squeeze)
    ]:

        if values.ndim != 2:

            raise ValueError(
                f"Invalid dimensions: {name}"
            )

        if values.shape[1] != expected_width:

            raise ValueError(
                f"Incorrect width: {name}"
            )

    # Verify that all stages have the same shape.
    if not (
        pregrasp.shape
        == grasp.shape
        == squeeze.shape
    ):

        raise ValueError(
            "Configuration shapes do not match."
        )

    # Count the grasps.
    grasp_count = len(grasp)

    # Compare against the original allocation.
    expected_count = int(row["est_grasps"])

    if grasp_count != expected_count:

        raise ValueError(
            f"Expected {expected_count} grasps, "
            f"but found {grasp_count}."
        )

    return record, grasp_count


# ==================================================
# SECTION 8: MAIN PROGRAM
# ==================================================

def main():

    arguments = get_arguments()

    # Read the original Team 3 allocation.
    rows = read_allocation()

    # Select the files for this test.
    selected = select_files(
        rows,
        arguments
    )

    print("=" * 50)
    print("TEAM 3 BODEX IMPORT PREPARATION")
    print("=" * 50)

    print("Total assigned files:", len(rows))

    print("Selected files:", len(selected))

    total_grasps = 0

    # Process each selected source file.
    for index, row in enumerate(selected, start=1):

        source_path = get_source_path(row)

        checksum = calculate_sha256(
            source_path
        )

        record, grasp_count = read_grasp_data(
            source_path,
            row
        )

        total_grasps += grasp_count

        # Display details during small tests.
        if len(selected) <= 12:

            print("\n" + "-" * 50)

            print("File number:", index)

            print(
                "Source:",
                row["source_file"]
            )

            print(
                "Object:",
                row["source_object_id"]
            )

            print(
                "Category:",
                row["category"]
            )

            print(
                "Scale:",
                row["scale"]
            )

            print(
                "Primary split:",
                row["split"]
            )

            print(
                "Official split:",
                row["source_official_split"]
            )

            print(
                "Grasps:",
                grasp_count
            )

            print(
                "Configurations:",
                grasp_count * 3
            )

            print(
                "SHA256:",
                checksum
            )

            print(
                "Scene path:",
                record.get("scene_path")
            )

            print("File verification: PASS")

        # Display progress during larger tests.
        elif index % 100 == 0:

            print(
                f"Processed {index} "
                f"of {len(selected)} files."
            )

    # Display the final preparation results.
    print("\n" + "=" * 50)

    print("PREPARATION SUMMARY")

    print("=" * 50)

    print(
        "Files processed:",
        len(selected)
    )

    print(
        "Total grasps:",
        total_grasps
    )

    print(
        "Total configurations:",
        total_grasps * 3
    )

    print(
        "Expected metric records:",
        total_grasps
    )

    print(
        "Expected validity records:",
        total_grasps * 5
    )

    print("\nPreparation completed successfully.")
    print("No database records inserted yet.")


# Execute the main program.
if __name__ == "__main__":
    main()
