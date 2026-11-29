# Team 3 – BODex Validation Report

## 1. Source Data Validation

All 9,552 allocated grasp files were accounted for, representing 796 distinct source objects.

| Hand | Files Checked | Grasps | Configurations |
|---|---:|---:|---:|
| Allegro | 3,184 | 451,800 | 1,355,400 |
| LEAP | 3,184 | 454,794 | 1,364,382 |
| Shadow | 3,184 | 453,350 | 1,360,050 |
| Total | 9,552 | 1,359,944 | 4,079,832 |

## 2. Configuration Count Validation

Each grasp contains three configurations: pregrasp, grasp and squeeze. The source configuration count was three times the grasp count for all three hands.

Result: PASS.

## 3. Joint-Limit Validation

All 54 evaluation joint limits were successfully populated in MySQL using the generated evaluation limits script.

| Hand | Passed | Failed | Failure Rate |
|---|---:|---:|---:|
| Allegro | 451,800 | 0 | 0% |
| LEAP | 451,243 | 3,551 | 0.780793% |
| Shadow | 453,350 | 0 | 0% |
| Total | 1,356,393 | 3,551 | 0.2611% |

Joint-limit failures were observed only in the LEAP hand. These failures are expected and should be recorded as validity flags rather than used to remove grasps.

## 4. Squeeze-Identity Validation

| Hand | Passed | Failed |
|---|---:|---:|
| Allegro | 451,800 | 0 |
| LEAP | 454,794 | 0 |
| Shadow | 453,350 | 0 |
| Total | 1,359,944 | 0 |

The squeeze-identity failure rate was 0% across all three hands.

Result: PASS.

## 5. Database Validation

Not done yet.

## 6. Processing Counts

| Stage | Count | Unit |
|---|---:|---|
| Selected | 9,552 | Grasp files |
| Checked | 9,552 | Grasp files |
| Parsed (source validation) | 1,359,944 | Grasps |
| Loaded | Pending | Grasps |
| Rejected | Pending | Grasps |
| Exported | Pending | Grasps |

## 7. Validation Scripts

- `check_schema.sql`
- `resolve_joint_limits.py`
- `schema/verified_evaluation_limits.sql`
- `etl/validate_bodex.py`
