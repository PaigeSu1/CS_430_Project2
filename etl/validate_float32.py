"""Read-only BODex float32 round-trip check against the existing Team 3 MySQL DB.

Run from repository root:
  python etl/validate_float32_roundtrip.py --data data --per-hand 5
  python etl/validate_float32_roundtrip.py --data data --per-hand 0 --output docs/float32_roundtrip_results.txt

No imports, data writes, schema changes, or DB commits occur.
By default, checks five *distinct source files per hand* (first grasp, all 3 stages).
--per-hand 0 scans every allocated file; full scan is expensive.
"""
import argparse
import csv
import json
import sys
from getpass import getpass
from pathlib import Path

import mysql.connector
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STAGES = {"pregrasp": "pregrasp_qpos", "grasp": "grasp_qpos", "squeeze": "squeeze_qpos"}
HAND_JOINTS = {"shadow": 22, "allegro": 16, "leap": 16}


def source_path_from_allocation(source_file: str, data_root: Path) -> Path:
    """Allocation stores archive::path/inside/archive; data contains the extracted path."""
    if "::" not in source_file:
        raise ValueError(f"Unexpected source_file: {source_file}")
    return data_root / source_file.split("::", 1)[1]


def select_files(allocations, per_hand: int):
    selected = []
    counts = {hand: 0 for hand in HAND_JOINTS}
    for row in allocations:
        rel = row["source_file"].split("::", 1)[-1]
        folder = rel.split("/", 1)[0]
        hand = folder.removeprefix("bodex_")
        if hand not in HAND_JOINTS:
            continue
        if per_hand == 0 or counts[hand] < per_hand:
            selected.append((hand, row))
            counts[hand] += 1
    return selected, counts


def reconstruct_stored_vector(fields):
    """7 root DOUBLE columns + JSON joint array; exactly the layout in the original NPY."""
    *root, joint_json = fields
    joints = json.loads(joint_json) if isinstance(joint_json, str) else joint_json
    if not isinstance(joints, list):
        raise ValueError("joint_values not a JSON array")
    return np.asarray([*root, *joints], dtype=np.float64)


def run_check(conn, selected, data_root: Path):
    checked = {h: 0 for h in HAND_JOINTS}
    failed = {h: 0 for h in HAND_JOINTS}
    missing_files = 0
    failures = []
    cursor = conn.cursor()
    try:
        for hand, row in selected:
            relative = row["source_file"].split("::", 1)[1]
            path = source_path_from_allocation(row["source_file"], data_root)
            if not path.is_file():
                missing_files += 1
                failures.append(f"MISSING SOURCE FILE: {relative}")
                continue
            record = np.load(path, allow_pickle=True).item()
            variant = path.stem
            object_code = row["source_object_id"]
            for stage, key in STAGES.items():
                source = np.asarray(record[key])
                if source.ndim != 2 or source.shape[1] != 7 + HAND_JOINTS[hand]:
                    failed[hand] += 1
                    failures.append(f"INVALID SOURCE SHAPE: {relative} {stage} {source.shape}")
                    continue
                # Sample first row only to avoid thousands of per-row queries per file.
                # Extend to every row only if complete precision validation is required.
                row_idx = 0
                cursor.execute("""
                    SELECT c.root_tx, c.root_ty, c.root_tz,
                           c.root_qw, c.root_qx, c.root_qy, c.root_qz,
                           c.joint_values
                    FROM grasp_configurations c
                    JOIN grasps g ON g.grasp_id = c.grasp_id
                    JOIN objects o ON o.object_id = g.object_id
                    WHERE o.dataset_code = 'bodex'
                      AND o.source_object_id = %s
                      AND g.gripper_id = %s
                      AND g.source_variant_id = %s
                      AND g.source_row_index = %s
                      AND c.stage = %s
                """, (object_code, f"bodex_{hand}_right", variant, row_idx, stage))
                result = cursor.fetchone()
                checked[hand] += 1
                if result is None:
                    failed[hand] += 1
                    failures.append(f"MISSING DATABASE STAGE: {object_code} {hand} {variant} {row_idx} {stage}")
                    continue
                actual = reconstruct_stored_vector(result)
                original = source[row_idx].astype(np.float32)
                if actual.shape != original.shape or not np.array_equal(actual.astype(np.float32), original):
                    failed[hand] += 1
                    failures.append(f"PRECISION MISMATCH: {object_code} {hand} {variant} {row_idx} {stage}")
    finally:
        cursor.close()
    return checked, failed, missing_files, failures


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", type=Path, default=ROOT / "data", help="Root of extracted source paths")
    p.add_argument("--allocation", type=Path, default=ROOT / "team_3.csv")
    p.add_argument("--per-hand", type=int, default=5, help="Number of distinct NPY files per hand, 0 = all")
    p.add_argument("--output", type=Path, help="Optional saved text report")
    p.add_argument("--mysql-user", default="root")
    p.add_argument("--mysql-host", default="127.0.0.1")
    p.add_argument("--mysql-database", default="cs430_team3")
    args = p.parse_args()
    if args.per_hand < 0:
        p.error("--per-hand must be nonnegative")
    with args.allocation.open(newline="", encoding="utf-8-sig") as f:
        allocations = list(csv.DictReader(f))
    selected, counts = select_files(allocations, args.per_hand)
    password = getpass(f"MySQL password for {args.mysql_user}: ")
    conn = mysql.connector.connect(host=args.mysql_host, user=args.mysql_user,
                                   password=password, database=args.mysql_database)
    try:
        checked, failed, missing, issues = run_check(conn, selected, args.data)
    finally:
        conn.close()
    lines = ["Team 3 BODex Float32 precision round-trip (database vs original NPY)",
             "NOTE: only row index 0 from each selected source NPY is tested.",
             f"Selected files per hand: {counts}", f"Missing source files: {missing}"]
    for hand in HAND_JOINTS:
        lines.append(f"{hand}: stages tested={checked[hand]}, mismatches/missing stages={failed[hand]}")
    status = "PASS (sample only)" if sum(failed.values()) == 0 and missing == 0 and all(checked.values()) else "FAIL / INCOMPLETE"
    lines.append(f"Result: {status}")
    if issues:
        lines.extend(["Issues:", *issues[:50]])
        if len(issues) > 50:
            lines.append(f"... {len(issues)-50} more issues omitted")
    content = "\n".join(lines) + "\n"
    print(content)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding="utf-8")
    return 0 if status.startswith("PASS") else 1


if __name__ == "__main__":
    sys.exit(main())
