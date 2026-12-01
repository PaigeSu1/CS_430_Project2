''' Old version of the data with 1 million + items to dnowload per hand 

import csv
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'team_3.csv').open()))
total=0
for r in rows:
    path=root/'data'/r['source_file'].split('::')[1]
    d=np.load(path,allow_pickle=True).item()
    a,b,c=(d[k] for k in ('pregrasp_qpos','grasp_qpos','squeeze_qpos'))
    assert a.shape==b.shape==c.shape
    assert len(b)==int(r['est_grasps'])
    total+=len(b)
assert len(rows)==9552 and total==1359944
print(len(rows), 'files;',total,'grasps;',total*3,'configurations')
'''

# Subsset of Data being loaded in 

from pathlib import Path
import numpy as np

from project_scope import (
    ROWS,
    FILE_COUNT,
    GRASP_COUNT,
    DATABASE
)

root = Path(__file__).resolve().parent

total = 0

print("SOURCE DATA VALIDATION")
print("Database mode:", DATABASE)
print("Expected files:", FILE_COUNT)
print("Expected grasps:", GRASP_COUNT)

# Check every selected source file.
for r in ROWS:

    path = root / "data" / r["source_file"].split("::")[1]

    if not path.is_file():
        raise FileNotFoundError(path)

    d = np.load(path, allow_pickle=True).item()

    a, b, c = (
        d[k] for k in (
            "pregrasp_qpos",
            "grasp_qpos",
            "squeeze_qpos"
        )
    )

    # All three configurations must have matching shapes.
    assert a.shape == b.shape == c.shape

    # Confirm the grasp count matches the allocation.
    assert len(b) == int(r["est_grasps"])

    total += len(b)

# Confirm all expected files and grasps were checked.
assert len(ROWS) == FILE_COUNT
assert total == GRASP_COUNT

print("Files checked:", len(ROWS))
print("Grasps checked:", total)
print("Configurations checked:", total * 3)
print("SOURCE DATA VALIDATION: PASS")
