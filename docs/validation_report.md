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

## 5. Database Validation (After ETL)

The database was checked using `validate_database.sql`. The following counts matched the expected counts.

| Table | Expected | Actual | Result |
|---|---:|---:|---|
| Objects | 796 | 796 | PASS |
| Asset files | 13,532 | 13,532 | PASS |
| Split assignments | 796 | 796 | PASS |
| Object physical properties | 12,736 | 12,736 | PASS |
| Grasps | 1,359,944 | 1,359,944 | PASS |
| Grasp configurations | 4,079,832 | 4,079,832 | PASS |
| Grasp metrics | 1,359,944 | 1,359,944 | PASS |
| Grasp validity flags | 6,799,720 | 6,799,720 | PASS |
| Scenes | 0 | 0 | PASS |
| Scene objects | 0 | 0 | PASS |
| Observations | 0 | 0 | PASS |

The grasp counts for all three hands matched the source counts. Each configuration stage contained 1,359,944 records. No grasps had an incorrect number of distinct stages. No duplicate object identifiers, grasp identifiers or source rows were found.

The team reported that the remaining database checks passed, including the distinct grasp file count, joint-limit flags, squeeze-identity flags, foreign key and orphan checks. The initial joint-dimension query returned an error, but the team confirmed that the remaining tests were subsequently completed. The database and foreign key results are saved in `database_validation_results.txt` and `foreign_key_validation_results.txt`. Exact counts for these remaining checks were not available in the material reviewed.

### Float32 Round-Trip Validation

A subset of 15 source files was selected, with five files from each robotic hand. The first grasp (row index 0) in each file was tested across the pregrasp, grasp and squeeze stages by comparing the original NumPy values with the values stored in MySQL.

| Hand | Files tested | Stages tested | Mismatches or missing stages | Result |
|---|---:|---:|---:|---|
| Shadow | 5 | 15 | 0 | PASS |
| Allegro | 5 | 15 | 0 | PASS |
| LEAP | 5 | 15 | 0 | PASS |
| Total | 15 | 45 | 0 | PASS |

The sample had a 100% pass rate, with no missing source files, mismatches or missing stages. Float32 precision was preserved for all configurations tested. Due to the size of the dataset, the test was performed on a subset rather than the entire dataset.

Results: `float32_validation_results.txt`.

## 6. Processing Counts

| Stage | Count | Unit |
|---|---:|---|
| Input (allocated files) | 9,552 | Grasp files |
| Selected | 9,552 | Grasp files |
| Checked | 9,552 | Grasp files |
| Parsed (unique source grasps) | 1,359,944 | Grasps |
| Loaded | 1,359,944 | Grasps |
| Rejected | Not supplied | Grasps |
| Exported | 1,359,944 | Grasps |

The loaded grasp count matches the source count. The total rejected count across ingest runs was not supplied. Original archive checksum verification is not documented in the available results.

## 7. Export Verification

| Export | Expected rows | Actual rows | Result |
|---|---:|---:|---|
| `export_manifest.csv` | 1,359,944 | 1,359,944 | PASS |
| `object_properties_export.csv` | 12,736 | 12,736 | PASS |
| `scene_links_export.csv` | 0 | 0 | PASS |
| `grasp_validity_export.csv` | 6,799,720 | 6,799,720 | PASS |
| `ingest_runs_export.csv` | Not specified | 9,566 | PASS |
| `grasp_configurations_export.csv` | 4,079,832 | 4,079,832 | PASS |

All six exports passed structural verification. Each had the expected number of columns and zero malformed rows. No expected row count was specified for the ingest runs export.

## 8. Validation Scripts

- `check_schema.sql`
- `resolve_joint_limits.py`
- `schema/verified_evaluation_limits.sql`
- `etl/validate_bodex.py`
- `sql/validate_database.sql`
- `etl/verify_exports.py`

Saved results: `source_validation_results.txt`, `database_validation_results.txt`, `foreign_key_validation_results.txt`, `float32_validation_results.txt` and `export_verification_results.txt`.
