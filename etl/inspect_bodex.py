
from pathlib import Path
import csv
import numpy as np


# Locate the main project directory.
# This script is located inside the etl folder.
ROOT = Path(__file__).resolve().parent.parent

# Locate the dataset and allocation file.
DATA = ROOT / "data"
ALLOCATION = ROOT / "team_3.csv"

# Display paths for troubleshooting.
print("PROJECT DIRECTORY:")
print(ROOT)

print("\nDATA DIRECTORY:")
print(DATA)

print("\nALLOCATION FILE:")
print(ALLOCATION)


# Verify that the required locations exist.
if not DATA.is_dir():
    raise FileNotFoundError(
        f"Data folder not found: {DATA}"
    )

if not ALLOCATION.is_file():
    raise FileNotFoundError(
        f"Allocation file not found: {ALLOCATION}"
    )


# Find an assigned Shadow grasp file
# using the original Team 3 allocation.
sample_file = None

with ALLOCATION.open(
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:

        source_file = row["source_file"]

        if "bodex_shadow" not in source_file:
            continue

        # Remove the original archive prefix.
        relative_path = source_file.split("::", 1)[-1]

        # Construct the local source file path.
        candidate = DATA / relative_path

        if candidate.is_file():
            sample_file = candidate
            break


# Verify that a source file was found.
if sample_file is None:
    raise FileNotFoundError(
        "No assigned Shadow grasp files found."
    )


# Display the selected original source file.
print("\nSOURCE FILE:")
print(sample_file.relative_to(ROOT))


# Load the trusted course research data.
record = np.load(
    sample_file,
    allow_pickle=True
).item()


# Display all available original fields.
print("\nAVAILABLE DATA FIELDS:")

for key in record:
    print(key)


# Inspect the three grasp configuration stages.
for stage in [
    "pregrasp_qpos",
    "grasp_qpos",
    "squeeze_qpos"
]:

    values = np.asarray(record[stage])

    print("\nSTAGE:", stage)
    print("Array shape:", values.shape)

    if len(values) > 0:

        first_grasp = values[0]

        print("First grasp:", first_grasp)

        print("Position:", first_grasp[:3])

        print("Quaternion:", first_grasp[3:7])

        print("Joint values:", first_grasp[7:])

        print("Number of joints:", len(first_grasp[7:]))


# Display the original scene path.
print("\nSCENE PATH:")
print(record.get("scene_path"))


print("\nInspection completed successfully.")
