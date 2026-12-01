# Team 3 — MySQL database design (stage 2)

This package implements the 20 logical tables from the project instructions, shared contract v1.1. It is a Team 3 implementation, not the instructor's original reference DDL. It does not import the dataset. Keep the prepared `data/` and `prep/` directories unchanged. The ERD is deferred.

## Index for Final Project Submission

[`team3_cs430_final/`](https://github.com/PaigeSu1/CS_430_Project2/tree/Working-majority-v1)
* [README.md](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/README.md)
* [requirements.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/requirements.txt)
* [config.example.env](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/config.example.env) *(not yet in branch)*
* `allocation/` *(not yet a folder in branch — currently at root: [`team_3.csv`](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/team_3.csv))*
  * [team_3.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/team_3.csv)
* [`schema/`](https://github.com/PaigeSu1/CS_430_Project2/tree/Working-majority-v1/schema)
  * [schema.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/schema/schema.sql)
  * [seed_reference_data.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/schema/seed_reference_data.sql)
  * [check_schema.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/schema/check_schema.sql)
  * [verified_evaluation_limits.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/schema/verified_evaluation_limits.sql)
  * [verified_evaluation_limits.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/schema/verified_evaluation_limits.csv)
* [`etl/`](https://github.com/PaigeSu1/CS_430_Project2/tree/Working-majority-v1/etl)
  * [db_connection.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/db_connection.py)
  * [inspect_bodex.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/inspect_bodex.py)
  * [validate_bodex.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/validate_bodex.py)
  * [validation_checks.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/validation_checks.py)
  * [import_bodex.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/import_bodex.py)
  * [export_data.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/export_data.py)
  * [generate_export_sql.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/generate_export_sql.py)
  * [verify_exports.py](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/etl/verify_exports.py)
* [`sql/`](https://github.com/PaigeSu1/CS_430_Project2/tree/Working-majority-v1/sql)
  * [queries.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/sql/queries.sql)
  * [export_queries.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/sql/export_queries.sql)
  * [validate_database.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/sql/validate_database.sql)
  * [views.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/sql/views.sql)
  * [test_connection.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/sql/test_connection.sql)
* [`docs/`](https://github.com/PaigeSu1/CS_430_Project2/tree/Working-majority-v1/docs)
  * [ER_Diagram.pdf](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/ER_Diagram.pdf)
  * [ER_Diagram.mwb](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/ER_Diagram.mwb)
  * [group_report.md](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/group_report.md)
  * [validation_report.md](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/validation_report.md)
  * [group_contribution.md](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/group_contribution.md)
  * [SHARED_DATABASE_CONTRACT.md](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/SHARED_DATABASE_CONTRACT.md)
  * [SOURCE INVENTORY .csv](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/SOURCE%20INVENTORY%20.csv)
  * [DATA_DICTIONARY.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/DATA_DICTIONARY.csv)
  * [team_3_data_dictionary.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/Working-majority-v1/docs/team_3_data_dictionary.csv)
  * [VALIDATION_LOG.csv](

      
## Create and inspect the database

Use MySQL 8.0.29+ or 8.4. In MySQL Workbench, connect to your running MySQL server, open and execute each script in order:

1. `schema/schema.sql`
2. `schema/seed_reference_data.sql`
3. `schema/check_schema.sql`

Alternatively, in the **MySQL command-line client** (not a PowerShell prompt), enter `SOURCE schema/schema.sql;`, then `SOURCE schema/seed_reference_data.sql;`, then `SOURCE schema/check_schema.sql;` from the package root. Start the client with `mysql -u root -p` (or your actual user), without putting the password in a file. If you lack CREATE DATABASE permission, have an administrator create `cs430_team3` and grant the appropriate privileges. Do not run against an existing incompatible schema: CREATE IF NOT EXISTS deliberately does not replace tables.

Expected: 20 tables, 3 dataset sources, 5 grippers, 3 hand models, 54 joint definitions, 9 metric definitions, 3 simulation protocols, 7 validity checks. All grasp and object data tables are initially empty. Reference rows are idempotent; no destructive DROP statements. The schema was structurally inspected, not executed on a MySQL server in this environment.

## Reference-data readiness

Initial evaluation limits: Allegro and Shadow from the course-pinned DexGraspBench XML. LEAP is a submodule include; its exact limits are intentionally NULL until verified. The initial Allegro synthesis names and limits come from the public BODex main URDF, not a proven dataset-release commit. LEAP and Shadow synthesis definitions remain NULL, not guessed. The instructor's contract explicitly says full joint rows are supplied separately; if obtainable, those take precedence. Do not claim the reference seed is a byte-for-byte replica of that missing file.

With internet access, run `python resolve_joint_limits.py` from the package directory. It fetches the exact GitHub commit and Menagerie submodule pin, parses explicit/inherited joint defaults, checks all 54 names, and emits `schema/verified_evaluation_limits.sql` and `.csv`. Execute that SQL, then `check_schema.sql` again. The resolver does not load raw grasp data. If it fails, retain the error and do not substitute ranges from a moving branch. Synthesis model definitions still require verification before final submission. Missing evaluation limits must block full validation/ETL; do not count them as passed or failed.

Sources: project PDF sections 5, 12, 13, 14, 16; https://github.com/JYChen18/DexGraspBench/commit/d9ea6cf ; https://raw.githubusercontent.com/JYChen18/DexGraspBench/d9ea6cf/assets/hand/allegro/right_hand.xml ; https://raw.githubusercontent.com/JYChen18/DexGraspBench/d9ea6cf/assets/hand/shadow/right_hand.xml ; https://raw.githubusercontent.com/JYChen18/DexGraspBench/d9ea6cf/assets/hand/leap/right_hand.xml ; https://raw.githubusercontent.com/JYChen18/BODex/main/src/curobo/content/assets/robot/allegro_description/allegro_hand_description_right.urdf .

## Design decisions and 3NF

- Object natural key is `(dataset_code, source_object_id)`. The PDF defines BODex `source_grasp_id` as `<hand>:<variant>:<row_index>` but calls it globally unique with dataset code; it repeats between objects. Use `UNIQUE(object_id,source_grasp_id)` internally and additionally `UNIQUE(source_asset_id,source_row_index)`. Export the original object ID and unchanged source grasp ID together, not local IDs. Seek instructor confirmation of this discrepancy.
- Every object has one split. Every grasp references an object and a gripper. Each configuration uses a composite primary key `(grasp_id,stage)`. Enums and primary keys prevent duplicate stages; ETL and validation enforce exactly three and the robot-specific JSON array length. JSON preserves the joint vector as the contract requires. `DOUBLE` and float32-to-float64 conversion preserve source precision. If preparation found nonfinite numbers, do not coerce or invent values: retain the raw file and settle a contract-compatible representation before importing those rows. All finite invalid checks retain the grasp with flags and unchanged metric.
- Dataset, metric, hand, joint, and protocol metadata are stored once; object-level splits are inherited, not repeated per grasp. Physical properties depend on `(object_id, source_variant_id, property_name)`; configuration values depend on `(grasp_id, stage)`. Source IDs, parsed variants and row indices are kept deliberately for provenance and deterministic reconstruction; document these controlled redundancies and verify consistency. Asset IDs are internal FKs to normalized file paths and checksums. Joins reconstruct the logical `source_file_relpath` and mesh path required by exports. All loaded data rows link to an ingest run. BODex scene configurations are NPY assets, not rows in `scenes`.
- `scene_key` is a generated helper to enforce NULL-safe uniqueness in validity flags. MySQL UNIQUE alone permits multiple NULLs. It is not exported.
- Three Dex-Net-only tables remain empty. Reference data for other datasets is seeded, but no other team's objects or grasps are imported. Metric units with no documented unit are NULL; export spelling of absent units and check origin must be compared with the instructor's exact contract if supplied. `load_time` is the local representation of the PDF's “load time” origin.
- Cross-table invariants (hand joint counts, stage completeness, source consistency, per-metric dataset compatibility) are enforced by ETL plus SQL validation; CHECK alone cannot reference other tables. Local surrogate IDs never appear in research exports. Missing physical properties are NULL with `set_by_protocol`, not zeros. Positive-only BODex metric is always one; never compute a success rate.


## Next stage

Send the output of `check_schema.sql` and `prep/preparation_summary.json` (especially nonfinite/rejected counts). Then implement batched ETL and validation using the actual prepared file inventory. This package does not yet contain the ETL, 16 project queries, two views, six exports, ERD, or final reports.
