
import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

# Three objects from the original Team 3 allocation.
OBJECTS = [
    "core_bottle_1ffd7113492d375593202bf99dddc268",
    "core_bottle_2722bec1947151b86e22e2d2f64c8cef",
    "core_bottle_289b2ca2562277a9ca3fbd0e4ec160a5"
]

# Read the original allocation without modifying it.
with (ROOT / "team_3.csv").open(
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)
    fields = reader.fieldnames
    rows = list(reader)

# Select only the three objects.
selected = [
    row for row in rows
    if row["source_object_id"] in OBJECTS
]

object_counts = Counter(
    row["source_object_id"] for row in selected
)

hand_counts = Counter()
grasp_counts = Counter()

for row in selected:

    hand = row["source_file"].split(".tar.gz::")[0]

    hand_counts[hand] += 1
    grasp_counts[hand] += int(row["est_grasps"])

# Confirm all required files are selected.
assert set(object_counts) == set(OBJECTS)
assert len(selected) == 36
assert all(n == 12 for n in object_counts.values())

assert hand_counts == {
    "allegro": 12,
    "leap": 12,
    "shadow": 12
}

# Save the smaller allocation separately.
output = ROOT / "team_3_subset.csv"

with output.open(
    "w",
    encoding="utf-8",
    newline=""
) as file:

    writer = csv.DictWriter(file, fieldnames=fields)

    writer.writeheader()
    writer.writerows(selected)

print("SUBSET CREATED SUCCESSFULLY")
print("Objects:", len(object_counts))
print("Files:", len(selected))

for hand in ["allegro", "leap", "shadow"]:

    print(
        hand,
        "Files:", hand_counts[hand],
        "Grasps:", grasp_counts[hand]
    )

print("Total grasps:", sum(grasp_counts.values()))
print("Output:", output.name)
