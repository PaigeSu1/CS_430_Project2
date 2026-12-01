import csv
import numpy as np
from pathlib import Path
import argparse

PROJECT = Path(__file__).resolve().parent.parent

parser = argparse.ArgumentParser()

parser.add_argument(
    "--data",
    type=Path,
    default=Path.home() / "Downloads/data"
)

args = parser.parse_args()

DATA = args.data

with open(PROJECT / "schema/verified_evaluation_limits.csv") as f:
    limits = list(csv.DictReader(f))

with open(PROJECT / "team_3.csv") as f:
    allocation = list(csv.DictReader(f))

TOLERANCE = 1e-6

for hand in ["allegro", "leap", "shadow"]:

    gid = f"bodex_{hand}_right"

    rows = sorted(
        [r for r in limits if r["gripper_id"] == gid],
        key=lambda r: int(r["joint_index"])
    )

    lower = np.array([
        float(r["mjcf_lower_rad"]) for r in rows
    ])

    upper = np.array([
        float(r["mjcf_upper_rad"]) for r in rows
    ])

    paths = [
        r["source_file"].split("::", 1)[-1]
        for r in allocation
        if r["source_file"].startswith(hand + ".tar.gz::")
    ]

    assert len(paths) == len(set(paths)) == 3184

    total = 0
    configurations = 0
    joint_failed = 0
    squeeze_failed = 0

    for path in paths:

        d = np.load(DATA / path, allow_pickle=True).item()

        p = d["pregrasp_qpos"].astype(np.float64)
        g = d["grasp_qpos"].astype(np.float64)
        s = d["squeeze_qpos"].astype(np.float64)

        # Configuration checks
        assert p.shape == g.shape == s.shape
        assert p.shape[1] == 7 + len(rows)

        total += len(g)
        configurations += len(p) + len(g) + len(s)

        # Joint-limit validation
        pre = p[:, 7:]
        grasp = g[:, 7:]

        bad_pre = (
            (pre < lower - TOLERANCE) |
            (pre > upper + TOLERANCE)
        ).any(axis=1)

        bad_grasp = (
            (grasp < lower - TOLERANCE) |
            (grasp > upper + TOLERANCE)
        ).any(axis=1)

        joint_failed += int(
            (bad_pre | bad_grasp).sum()
        )

        # Squeeze-identity validation
        bad_root = (s[:, :7] != g[:, :7]).any(axis=1)

        expected_squeeze = 2 * grasp - pre

        bad_squeeze = (
            np.abs(s[:, 7:] - expected_squeeze)
            > TOLERANCE
        ).any(axis=1)

        squeeze_failed += int(
            (bad_root | bad_squeeze).sum()
        )

    print("\nHand:", hand)
    print("Files checked:", len(paths))
    print("Total grasps:", total)
    print("Total configurations:", configurations)
    print("Expected configurations:", 3 * total)

    print("Joint-limit passed:", total - joint_failed)
    print("Joint-limit failed:", joint_failed)
    print("Joint-limit failure rate:",
          round(100 * joint_failed / total, 6), "%")

    print("Squeeze-identity passed:", total - squeeze_failed)
    print("Squeeze-identity failed:", squeeze_failed)
    print("Squeeze-identity failure rate:",
          round(100 * squeeze_failed / total, 6), "%")