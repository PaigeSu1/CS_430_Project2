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
