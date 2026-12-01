
from pathlib import Path
import csv
import numpy as np

from validation_checks import validate_grasp
from db_connection import connect_to_database


# Locate the project directory.
ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "data"
ALLOCATION = ROOT / "team_3.csv"


# Select one actual assigned Shadow grasp file.
with ALLOCATION.open(
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        if "bodex_shadow" in row["source_file"]:

            selected_row = row
            break


# Locate the original file.
relative_path = selected_row["source_file"].split(
    "::", 1
)[1]

source_file = DATA / relative_path

print("Testing file:")
print(relative_path)


# Load the original BODex configurations.
record = np.load(
    source_file,
    allow_pickle=True
).item()

pregrasp = record["pregrasp_qpos"]
grasp = record["grasp_qpos"]
squeeze = record["squeeze_qpos"]


# Connect to MySQL and retrieve the verified
# evaluation joint limits.
connection = connect_to_database()
cursor = connection.cursor()

try:

    cursor.execute("""
        SELECT
            mjcf_lower_rad,
            mjcf_upper_rad
        FROM hand_joints
        WHERE gripper_id = %s
        ORDER BY joint_index
    """, ("bodex_shadow_right",))

    limits = cursor.fetchall()

finally:

    cursor.close()
    connection.close()


# Verify that Shadow has 22 joint definitions.
if len(limits) != 22:
    raise ValueError(
        "Expected 22 Shadow joint definitions."
    )

lower_limits = np.array(
    [row[0] for row in limits],
    dtype=np.float64
)

upper_limits = np.array(
    [row[1] for row in limits],
    dtype=np.float64
)


# Construct the expected original scene path.
object_code = selected_row["source_object_id"]
variant = source_file.stem

expected_scene_path = (
    f"assets/object/DGN_2k/scene_cfg/"
    f"{object_code}/floating/{variant}.npy"
)


# Test the first grasp in the selected file.
results = validate_grasp(
    pregrasp[0],
    grasp[0],
    squeeze[0],
    lower_limits,
    upper_limits,
    record["scene_path"],
    expected_scene_path
)


# Display all five validation outcomes.
print("\nVALIDATION RESULTS:")

for check, passed in results.items():

    status = "PASS" if passed else "FAIL"

    print(f"{check}: {status}")

print("\nValidation test completed.")