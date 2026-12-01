
from pathlib import Path
from collections import Counter

import argparse
import csv
import hashlib
import json
import uuid
import numpy as np

from db_connection import connect_to_database
from validation_checks import validate_grasp
from project_scope import ALLOCATION, DATABASE

# ==================================================
# 1. PROJECT LOCATIONS
# ==================================================

'''
Oringal way to access 1 million+ data part of data set  

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ALLOCATION = ROOT / "team_3.csv"
'''

#subset version 
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

DATASET = "bodex"

HANDS = {
    "shadow": "bodex_shadow_right",
    "allegro": "bodex_allegro_right",
    "leap": "bodex_leap_right"
}


# ==================================================
# 2. COMMAND-LINE ARGUMENTS
# ==================================================

def get_arguments():

    parser = argparse.ArgumentParser(
        description="Team 3 BODex MySQL Importer"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None
    )

    parser.add_argument(
        "--object",
        type=str,
        default=None
    )

    return parser.parse_args()


# ==================================================
# 3. READ THE ORIGINAL ALLOCATION
# ==================================================

def read_allocation():

    with ALLOCATION.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def select_files(rows, arguments):

    if arguments.object is not None:

        rows = [
            row for row in rows
            if row["source_object_id"]
            == arguments.object
        ]

    if arguments.limit is not None:

        if arguments.limit <= 0:
            raise ValueError("Limit must be positive.")

        rows = rows[:arguments.limit]

    if not rows:
        raise ValueError("No files selected.")

    return rows


# ==================================================
# 4. SOURCE FILE LOCATIONS AND CHECKSUMS
# ==================================================

def get_source_path(reference):

    relative = reference.split("::", 1)[-1]

    path = DATA / relative

    if not path.is_file():
        raise FileNotFoundError(path)

    return path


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
# 5. LOAD VERIFIED JOINT LIMITS
# ==================================================

def load_joint_limits(cursor):

    limits = {}

    for hand, gripper_id in HANDS.items():

        cursor.execute("""
            SELECT
                joint_index,
                mjcf_lower_rad,
                mjcf_upper_rad
            FROM hand_joints
            WHERE gripper_id = %s
            ORDER BY joint_index
        """, (gripper_id,))

        rows = cursor.fetchall()

        expected = 22 if hand == "shadow" else 16

        if len(rows) != expected:
            raise ValueError(
                f"Incorrect joint count for {hand}"
            )

        if [r[0] for r in rows] != list(range(expected)):
            raise ValueError(
                f"Incorrect joint order for {hand}"
            )

        lower = np.array(
            [row[1] for row in rows],
            dtype=np.float64
        )

        upper = np.array(
            [row[2] for row in rows],
            dtype=np.float64
        )

        if not np.isfinite(lower).all():
            raise ValueError(
                f"Missing lower limits for {hand}"
            )

        if not np.isfinite(upper).all():
            raise ValueError(
                f"Missing upper limits for {hand}"
            )

        if np.any(lower > upper):
            raise ValueError(
                f"Invalid joint limits for {hand}"
            )

        limits[hand] = (lower, upper)

    return limits


# ==================================================
# 6. INGEST RUN MANAGEMENT
# ==================================================

def create_ingest_run(cursor):

    run_id = str(uuid.uuid4())

    cursor.execute("SELECT VERSION()")
    mysql_version = cursor.fetchone()[0]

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


def update_ingest_run(
    cursor,
    run_id,
    parsed,
    loaded,
    rejected,
    summary,
    finished=False
):

    cursor.execute("""
        UPDATE ingest_runs
        SET rows_parsed = %s,
            rows_loaded = %s,
            rows_rejected = %s,
            validation_summary = %s,
            finished_at_utc =
                CASE WHEN %s
                THEN UTC_TIMESTAMP(6)
                ELSE NULL END
        WHERE ingest_run_id = %s
    """, (
        parsed,
        loaded,
        rejected,
        json.dumps(summary),
        finished,
        run_id
    ))


# ==================================================
# 7. REGISTER ORIGINAL SOURCE ASSETS
# ==================================================

def register_asset(
    cursor,
    reference,
    path,
    kind,
    run_id
):

    relative = reference.split("::", 1)[-1]

    checksum = calculate_sha256(path)

    cursor.execute("""
        SELECT asset_id, sha256
        FROM asset_files
        WHERE dataset_code = %s
          AND source_file_relpath = %s
    """, (DATASET, relative))

    existing = cursor.fetchone()

    if existing is not None:

        if existing[1] != checksum:
            raise ValueError(
                f"Source checksum changed: {relative}"
            )

        return existing[0], checksum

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
        DATASET,
        relative,
        kind,
        reference,
        path.relative_to(ROOT).as_posix(),
        checksum,
        path.stat().st_size,
        "available",
        run_id
    ))

    return cursor.lastrowid, checksum


# ==================================================
# 8. REGISTER OBJECTS
# ==================================================

def register_object(
    cursor,
    row,
    mesh_asset_id,
    run_id
):

    cursor.execute("""
        SELECT object_id, category, mesh_asset_id
        FROM objects
        WHERE dataset_code = %s
          AND source_object_id = %s
    """, (
        DATASET,
        row["source_object_id"]
    ))

    existing = cursor.fetchone()

    if existing is not None:

        if existing[1] != row["category"]:
            raise ValueError("Conflicting category.")

        if existing[2] != mesh_asset_id:
            raise ValueError("Conflicting mesh.")

        return existing[0]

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
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        DATASET,
        row["source_object_id"],
        row["category"],
        mesh_asset_id,
        None,
        "object",
        run_id
    ))

    return cursor.lastrowid


# ==================================================
# 9. REGISTER SPLIT ASSIGNMENTS
# ==================================================

def register_split(cursor, object_id, row, run_id):

    expected = (
        row["split"],
        row["split_origin"],
        row["source_official_split"]
    )

    cursor.execute("""
        SELECT split, split_origin, source_official_split
        FROM split_assignments
        WHERE object_id = %s
    """, (object_id,))

    existing = cursor.fetchone()

    if existing is not None:

        if existing != expected:
            raise ValueError("Conflicting split.")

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
        *expected,
        run_id
    ))


# ==================================================
# 10. REGISTER PHYSICAL PROPERTIES
# ==================================================

def register_physical_properties(
    cursor,
    object_id,
    object_code,
    variant,
    scene_asset_id,
    scene_path,
    expected_scale,
    run_id
):

    scene_record = np.load(
        scene_path,
        allow_pickle=True
    ).item()

    scale = np.asarray(
        scene_record["scene"][object_code]["scale"],
        dtype=np.float64
    )

    if scale.shape != (3,):
        raise ValueError("Invalid scene scale.")

    if not np.allclose(
        scale,
        expected_scale,
        atol=1e-8,
        rtol=0
    ):
        raise ValueError("Scene scale mismatch.")

    properties = [
        (
            "scale",
            float(scale[0]),
            json.dumps(scale.tolist()),
            "present",
            f"scene.{object_code}.scale",
            scene_asset_id
        ),
        (
            "mass", None, None,
            "set_by_protocol", None, None
        ),
        (
            "density", None, None,
            "set_by_protocol", None, None
        ),
        (
            "friction", None, None,
            "set_by_protocol", None, None
        )
    ]

    for name, value, value_json, state, field, asset in properties:

        cursor.execute("""
            SELECT property_name
            FROM object_physical_properties
            WHERE object_id = %s
              AND source_variant_id = %s
              AND property_name = %s
        """, (object_id, variant, name))

        if cursor.fetchone() is not None:
            continue

        cursor.execute("""
            INSERT INTO object_physical_properties (
                object_id,
                source_variant_id,
                property_name,
                value,
                value_json,
                unit,
                unit_status,
                value_state,
                source_field,
                source_asset_id,
                ingest_run_id
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
        """, (
            object_id,
            variant,
            name,
            value,
            value_json,
            None,
            "not_stated_in_source",
            state,
            field,
            asset,
            run_id
        ))


# ==================================================
# 11. FILE-LEVEL IMPORT PROVENANCE
# ==================================================

def register_ingest_file(
    cursor,
    run_id,
    asset_id,
    checksum,
    file_size,
    parsed,
    loaded,
    rejected,
    summary
):

    cursor.execute("""
        INSERT INTO ingest_run_files (
            ingest_run_id,
            asset_id,
            source_file_sha256,
            source_file_bytes,
            rows_parsed,
            rows_loaded,
            rows_rejected,
            validation_summary
        )
        VALUES (
            %s, %s, %s, %s,
            %s, %s, %s, %s
        )
    """, (
        run_id,
        asset_id,
        checksum,
        file_size,
        parsed,
        loaded,
        rejected,
        json.dumps(summary)
    ))


# ==================================================
# 12. IMPORT ONE COMPLETE SOURCE FILE
# ==================================================

def import_source_file(
    cursor,
    row,
    run_id,
    joint_limits
):

    source_path = get_source_path(row["source_file"])

    object_code = row["source_object_id"]

    variant = source_path.stem

    relative = row["source_file"].split("::", 1)[-1]

    hand = relative.split("/")[0].replace("bodex_", "")

    gripper_id = HANDS[hand]

    lower, upper = joint_limits[hand]

    expected_width = 7 + len(lower)

    expected_count = int(row["est_grasps"])

    # Read original grasp arrays.
    record = np.load(
        source_path,
        allow_pickle=True
    ).item()

    stages = {
        "pregrasp": np.asarray(
            record["pregrasp_qpos"],
            dtype=np.float64
        ),
        "grasp": np.asarray(
            record["grasp_qpos"],
            dtype=np.float64
        ),
        "squeeze": np.asarray(
            record["squeeze_qpos"],
            dtype=np.float64
        )
    }

    for stage, values in stages.items():

        if values.shape != (
            expected_count,
            expected_width
        ):
            raise ValueError(
                f"Invalid {stage} shape: {values.shape}"
            )

        if not np.isfinite(values).all():
            raise ValueError(
                f"Nonfinite values in {stage}"
            )

    # Register the original grasp file.
    source_asset_id, checksum = register_asset(
        cursor,
        row["source_file"],
        source_path,
        "npy",
        run_id
    )

    # Check for previously imported grasps.
    cursor.execute("""
        SELECT COUNT(*)
        FROM grasps
        WHERE source_asset_id = %s
    """, (source_asset_id,))

    existing_count = cursor.fetchone()[0]

    if existing_count == expected_count and existing_count > 0:

        summary = {
            "status": "already_imported",
            "skipped": existing_count
        }

        register_ingest_file(
            cursor,
            run_id,
            source_asset_id,
            checksum,
            source_path.stat().st_size,
            expected_count,
            0,
            0,
            summary
        )

        return expected_count, 0, summary

    if existing_count != 0:
        raise ValueError(
            "Partial previous import detected."
        )

    # Register the original mesh.
    mesh_reference = row["mesh_reference"]

    mesh_path = get_source_path(mesh_reference)

    mesh_asset_id, _ = register_asset(
        cursor,
        mesh_reference,
        mesh_path,
        "mesh",
        run_id
    )

    # Register the original scene configuration.
    scene_relative = (
        f"DGN_2k/scene_cfg/{object_code}/"
        f"floating/{variant}.npy"
    )

    scene_path = DATA / scene_relative

    expected_scene_path = (
        f"assets/object/{scene_relative}"
    )

    scene_asset_id, _ = register_asset(
        cursor,
        scene_relative,
        scene_path,
        "npy",
        run_id
    )

    # Register object and split information.
    object_id = register_object(
        cursor,
        row,
        mesh_asset_id,
        run_id
    )

    register_split(
        cursor,
        object_id,
        row,
        run_id
    )

    register_physical_properties(
        cursor,
        object_id,
        object_code,
        variant,
        scene_asset_id,
        scene_path,
        float(row["scale"]),
        run_id
    )

    # Prepare grasp records.
    grasp_rows = []

    for index in range(expected_count):

        source_grasp_id = (
            f"{hand}:{variant}:{index}"
        )

        grasp_rows.append((
            object_id,
            source_grasp_id,
            gripper_id,
            variant,
            index,
            "floating_hand_qpos",
            "hand_root",
            "object",
            "m",
            source_asset_id,
            scene_asset_id,
            run_id
        ))

    cursor.executemany("""
        INSERT INTO grasps (
            object_id,
            source_grasp_id,
            gripper_id,
            source_variant_id,
            source_row_index,
            pose_representation,
            pose_from_frame,
            pose_to_frame,
            translation_unit,
            source_asset_id,
            scene_cfg_asset_id,
            ingest_run_id
        )
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s
        )
    """, grasp_rows)

    # Retrieve the generated database IDs.
    cursor.execute("""
        SELECT source_row_index, grasp_id
        FROM grasps
        WHERE source_asset_id = %s
    """, (source_asset_id,))

    grasp_ids = dict(cursor.fetchall())

    configuration_rows = []
    metric_rows = []
    validity_rows = []

    failures = Counter()

    # Prepare child records for each grasp.
    for index in range(expected_count):

        grasp_id = grasp_ids[index]

        for stage, values in stages.items():

            configuration = values[index]

            root = configuration[:7].tolist()

            joints = configuration[7:].tolist()

            configuration_rows.append((
                grasp_id,
                stage,
                *root,
                json.dumps(joints),
                run_id
            ))

        # Original BODex files contain successful grasps.
        metric_rows.append((
            grasp_id,
            "bodex_sim_pass_6dir",
            1,
            "present",
            run_id
        ))

        results = validate_grasp(
            stages["pregrasp"][index],
            stages["grasp"][index],
            stages["squeeze"][index],
            lower,
            upper,
            record["scene_path"],
            expected_scene_path
        )

        for check_code, passed in results.items():

            if not passed:
                failures[check_code] += 1

            validity_rows.append((
                grasp_id,
                check_code,
                None,
                int(passed),
                run_id
            ))

    # Insert all three configuration stages.
    cursor.executemany("""
        INSERT INTO grasp_configurations (
            grasp_id,
            stage,
            root_tx,
            root_ty,
            root_tz,
            root_qw,
            root_qx,
            root_qy,
            root_qz,
            joint_values,
            ingest_run_id
        )
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s
        )
    """, configuration_rows)

    # Insert source metric records.
    cursor.executemany("""
        INSERT INTO grasp_metrics (
            grasp_id,
            metric_name,
            metric_value,
            value_state,
            ingest_run_id
        )
        VALUES (%s, %s, %s, %s, %s)
    """, metric_rows)

    # Insert five validity outcomes per grasp.
    cursor.executemany("""
        INSERT INTO grasp_validity_flags (
            grasp_id,
            check_code,
            source_value,
            passed,
            ingest_run_id
        )
        VALUES (%s, %s, %s, %s, %s)
    """, validity_rows)

    summary = {
        "status": "loaded",
        "configurations": len(configuration_rows),
        "metrics": len(metric_rows),
        "validity_flags": len(validity_rows),
        "failed_checks": dict(failures)
    }

    register_ingest_file(
        cursor,
        run_id,
        source_asset_id,
        checksum,
        source_path.stat().st_size,
        expected_count,
        expected_count,
        0,
        summary
    )

    return expected_count, expected_count, summary


# ==================================================
# 13. MAIN IMPORT PROGRAM
# ==================================================

def main():

    arguments = get_arguments()

    rows = read_allocation()

    selected = select_files(rows, arguments)

    print("=" * 50)
    print("TEAM 3 BODEX DATABASE IMPORT")
    print("=" * 50)

    print("Selected files:", len(selected))

connection = connect_to_database()

    # Confirm that the correct database is selected.
safety_cursor = connection.cursor()

safety_cursor.execute("SELECT DATABASE()")

actual_database = safety_cursor.fetchone()[0]

safety_cursor.close()

if actual_database != DATABASE:

    connection.close()

    raise RuntimeError(
        f"Incorrect database: {actual_database}. "
        f"Expected: {DATABASE}"
    )

print("Confirmed target database:", actual_database)

connection.autocommit = False

cursor = connection.cursor()

total_parsed = 0
total_loaded = 0
total_skipped = 0
completed_files = 0

failed_checks = Counter()

run_id = None

try:

        joint_limits = load_joint_limits(cursor)

        run_id = create_ingest_run(cursor)

        connection.commit()

        print("Ingest run:", run_id)

        for index, row in enumerate(selected, start=1):

            parsed, loaded, summary = import_source_file(
                cursor,
                row,
                run_id,
                joint_limits
            )

            # Commit each complete source file.
            connection.commit()

            total_parsed += parsed
            total_loaded += loaded
            total_skipped += parsed - loaded
            completed_files += 1

            failed_checks.update(
                summary.get("failed_checks", {})
            )

            # Save progress in the ingest run.
            update_ingest_run(
                cursor,
                run_id,
                total_parsed,
                total_loaded,
                0,
                {
                    "status": "running",
                    "completed_files": completed_files,
                    "skipped": total_skipped,
                    "failed_checks": dict(failed_checks)
                }
            )

            connection.commit()

            if (
                len(selected) <= 12
                or index % 25 == 0
                or index == len(selected)
            ):

                print(
                    f"File {index}/{len(selected)} | "
                    f"Loaded: {total_loaded:,} | "
                    f"Skipped: {total_skipped:,}",
                    flush=True
                )

        update_ingest_run(
            cursor,
            run_id,
            total_parsed,
            total_loaded,
            0,
            {
                "status": "completed",
                "completed_files": completed_files,
                "skipped": total_skipped,
                "failed_checks": dict(failed_checks)
            },
            finished=True
        )

        connection.commit()

        print("\nIMPORT SUMMARY")
        print("Files completed:", completed_files)
        print("Grasps parsed:", total_parsed)
        print("New grasps loaded:", total_loaded)
        print("Existing grasps skipped:", total_skipped)
        print("Failed validity checks:", dict(failed_checks))
        print("Import completed successfully.")

except (Exception, KeyboardInterrupt) as error:

        # Undo the current incomplete transaction.
        connection.rollback()

        if run_id is not None:

            update_ingest_run(
                cursor,
                run_id,
                total_parsed,
                total_loaded,
                0,
                {
                    "status": "interrupted",
                    "completed_files": completed_files,
                    "error": str(error),
                    "failed_checks": dict(failed_checks)
                },
                finished=True
            )

            connection.commit()

        print("\nIMPORT STOPPED:", error)

        print(
            "Previously committed files remain "
            "in the database."
        )

        raise

finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()