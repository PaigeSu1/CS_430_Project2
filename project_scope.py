import os
import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

# Default to the original full project.
SUBSET_MODE = os.getenv("BODEX_SUBSET", "0") == "1"

# Select the correct allocation.
ALLOCATION = ROOT / (
    "team_3_subset.csv"
    if SUBSET_MODE
    else "team_3.csv"
)

# Select the correct database.
DATABASE = (
    "cs430_team3_test"
    if SUBSET_MODE
    else "cs430_team3"
)

# Keep test results separate from full results.
EXPORT_DIRECTORY = ROOT / (
    "test_exports"
    if SUBSET_MODE
    else "exports"
)

DOCS_DIRECTORY = ROOT / (
    "test_results"
    if SUBSET_MODE
    else "docs"
)

# Read the selected allocation.
with ALLOCATION.open(
    encoding="utf-8-sig",
    newline=""
) as file:

    ROWS = list(csv.DictReader(file))

# Calculate expected counts.
OBJECT_COUNT = len({
    row["source_object_id"] for row in ROWS
})

FILE_COUNT = len(ROWS)

GRASP_COUNT = sum(
    int(row["est_grasps"]) for row in ROWS
)

CONFIGURATION_COUNT = GRASP_COUNT * 3
VALIDITY_COUNT = GRASP_COUNT * 5
PROPERTY_COUNT = OBJECT_COUNT * 16
ASSET_COUNT = OBJECT_COUNT * 17

HAND_COUNTS = Counter()

for row in ROWS:

    hand = row["source_file"].split(".tar.gz::")[0]

    HAND_COUNTS[hand] += int(row["est_grasps"])

SPLIT_COUNTS = Counter({
    row["source_object_id"]: row["split"]
    for row in ROWS
}.values())

EXPECTED_EXPORTS = {
    "export_manifest.csv": GRASP_COUNT,
    "object_properties_export.csv": PROPERTY_COUNT,
    "scene_links_export.csv": 0,
    "grasp_validity_export.csv": VALIDITY_COUNT,
    "ingest_runs_export.csv": None,
    "grasp_configurations_export.csv": CONFIGURATION_COUNT
}

EXPECTED_TABLES = {
    "objects": OBJECT_COUNT,
    "asset_files": ASSET_COUNT,
    "split_assignments": OBJECT_COUNT,
    "object_physical_properties": PROPERTY_COUNT,
    "grasps": GRASP_COUNT,
    "grasp_configurations": CONFIGURATION_COUNT,
    "grasp_metrics": GRASP_COUNT,
    "grasp_validity_flags": VALIDITY_COUNT,
    "scenes": 0,
    "scene_objects": 0,
    "observations": 0
}

if __name__ == "__main__":

    print("Subset mode:", SUBSET_MODE)
    print("Allocation:", ALLOCATION.name)
    print("Database:", DATABASE)
    print("Objects:", OBJECT_COUNT)
    print("Files:", FILE_COUNT)
    print("Grasps:", GRASP_COUNT)
    print("Configurations:", CONFIGURATION_COUNT)
    print("Validity records:", VALIDITY_COUNT)
    print("Hand counts:", dict(HAND_COUNTS))
    print("Split counts:", dict(SPLIT_COUNTS))
