# Team 3 — MySQL Database Design 

This package implements the 20 logical tables from the project instructions, shared contract v1.1. It is a Team 3 implementation, not the instructor's original reference DDL. It does not import the dataset. The BODex data has been imported through the ETL pipeline, and the project implementation and documentation are complete. The ERD is included in the project documentation. Keep the prepared data/ and prep/ directories unchanged.

## Index for Final Project Submission

[`team3_cs430_final/`](https://github.com/PaigeSu1/CS_430_Project2/tree/main)
* [README.md](https://github.com/PaigeSu1/CS_430_Project2/blob/main/README.md)
* [requirements.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/requirements.txt)
* [Configuration Information](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/db_connection.py)
  * [.gitignore](https://github.com/PaigeSu1/CS_430_Project2/blob/main/.gitignore)
* [`allocation/`](https://github.com/PaigeSu1/CS_430_Project2/blob/main/team_3.csv) *(stored at repository root as `team_3.csv`)*
  * [team_3.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/team_3.csv)
* [`schema/`](https://github.com/PaigeSu1/CS_430_Project2/tree/main/schema)
  * [schema.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/schema/schema.sql)
  * [seed_reference_data.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/schema/seed_reference_data.sql)
  * [check_schema.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/schema/check_schema.sql)
  * [verified_evaluation_limits.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/schema/verified_evaluation_limits.sql)
  * [verified_evaluation_limits.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/schema/verified_evaluation_limits.csv)
* [`etl/`](https://github.com/PaigeSu1/CS_430_Project2/tree/main/etl)
  * [db_connection.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/db_connection.py)
  * [inspect_bodex.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/inspect_bodex.py)
  * [validate_bodex.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/validate_bodex.py)
  * [validation_checks.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/validation_checks.py)
  * [test_validation.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/test_validation.py)
  * [prepare_import.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/prepare_import.py)
  * [test_database_import.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/test_database_import.py)
  * [import_bodex.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/import_bodex.py)
  * [export_data.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/export_data.py)
  * [generate_export_sql.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/generate_export_sql.py)
  * [verify_exports.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/etl/verify_exports.py)
* [`sql/`](https://github.com/PaigeSu1/CS_430_Project2/tree/main/sql)
  * [queries.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/sql/queries.sql)
  * [export_queries.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/sql/export_queries.sql)
  * [validate_database.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/sql/validate_database.sql)
  * [views.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/sql/views.sql)
  * [test_connection.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/sql/test_connection.sql)
* [`docs/`](https://github.com/PaigeSu1/CS_430_Project2/tree/main/docs)
  * [ER_Diagram.pdf](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/ER_Diagram.pdf)
  * [ER_Diagram.mwb](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/ER_Diagram.mwb)
  * [group_report.md](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/group_report.md)
  * [validation_report.md](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/validation_report.md)
  * [group_contributions.md](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/group_contributions.md)
  * [SOURCE_INVENTORY.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/SOURCE%20INVENTORY%20.csv)
  * [DATA_DICTIONARY.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/DATA_DICTIONARY.csv)
  * [VALIDATION_LOG.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/VALIDATION_LOG.csv)
  * [team_3_data_dictionary.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/team_3_data_dictionary.csv)
  * [SHARED_DATABASE_CONTRACT.md](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/SHARED_DATABASE_CONTRACT.md)
  * [CS430_Project_Instructions.pdf](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/CS430_Project_Instructions.pdf)
  * [CS430_Project_Lecture.pdf](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/CS430_Project_Lecture.pdf)
  * [source_validation_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/source_validation_results.txt)
  * [export_verification_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/export_verification_results.txt)
  * [original_team_README.md](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/original_team_README.md)
  * [primary_split.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/primary_split.csv)
  * [sample_allocation.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/docs/sample_allocation.csv)
* [`Additional References/`](https://github.com/PaigeSu1/CS_430_Project2/tree/main/Addtional%20References)
  * [database_validation_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/Addtional%20References/database_validation_results.txt)
  * [export_verification_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/Addtional%20References/export_verification_results.txt)
  * [float32_validation_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/Addtional%20References/float32_validation_results.txt)
  * [foreign_key_validation_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/Addtional%20References/foreign_key_validation_results.txt)
  * [reproduction_results.txt](https://github.com/PaigeSu1/CS_430_Project2/blob/main/Addtional%20References/reproduction_results.txt)
* **Additional Root Project Files**
  * [rebuild_project.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/rebuild_project.py)
  * [prepare_team3_v2.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/prepare_team3_v2.py)
  * [resolve_joint_limits.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/resolve_joint_limits.py)
  * [check_data.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/check_data.py)
  * [test_mysql.py](https://github.com/PaigeSu1/CS_430_Project2/blob/main/test_mysql.py)
  * [schema.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/schema.sql)
  * [check_schema.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/check_schema.sql)
  * [seed_reference_data.sql](https://github.com/PaigeSu1/CS_430_Project2/blob/main/seed_reference_data.sql)
  * [scale010.npy](https://github.com/PaigeSu1/CS_430_Project2/blob/main/scale010.npy)
  * [BODex Research Paper](https://github.com/PaigeSu1/CS_430_Project2/blob/main/2412.16490v3.pdf)
  * [DATA_DICTIONARY.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/DATA_DICTIONARY.csv)
  * [team_3_data_dictionary.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/team_3_data_dictionary.csv)
  * [SOURCE_INVENTORY.csv](https://github.com/PaigeSu1/CS_430_Project2/blob/main/SOURCE%20INVENTORY%20.csv)
* [`exports/`](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing) *(stored in the exports folder in Google Drive)*
  * [export_manifest.csv](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing)
  * [object_properties_export.csv](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing)
  * [scene_links_export.csv](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing)
  * [grasp_validity_export.csv](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing)
  * [ingest_runs_export.csv](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing)
  * [grasp_configurations_export.csv](https://drive.google.com/drive/folders/1K5DzUf4QtPHZmwik2Clkoz0muhsvRzQW?usp=sharing)
      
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

## File Descriptions

### Root folder

| File | Description |
|------|-------------|
| `README.md` | Project overview, setup instructions and design decisions. |
| `check_schema.sql` | Checks that the database structure and reference data are present. |
| `schema.sql` | Creates the 20 database tables and their constraints. |
| `seed_reference_data.sql` | Populates the reference tables (datasets, grippers, metrics, validity checks). |
| `resolve_joint_limits.py` |  Downloads the hand model XML files at the pinned DexGraspBench commit and extracts the limits for all 54 joints. Writes `schema/verified_evaluation_limits.sql` and `.csv`. Requires internet and does not modify MySQL. |
| `prepare_team3_v2.py` | Verifies the four BODex archives and `team_3.csv` by checksum, then extracts only Team 3's files into `data/`. Writes audit reports and a PASS/REVIEW_REQUIRED summary to `prep/`. Requires NumPy; it does not create a database. |
| `check_data.py` | Quick check of the extracted data. Confirms that all 9,552 grasp files load, that the three stage arrays match in shape, and that grasp counts match `team_3.csv`. Passes only at 1,359,944 grasps in total. |
| `test_mysql.py` | Connection test. Prompts for a MySQL user (default `root`) and password, connects to `cs430_team3` on localhost, and prints the list of tables. If it prints the 20 tables, the connection and schema are working. |
| `requirements.txt` | Lists the Python packages needed to run the scripts (NumPy and MySQL Connector). Install them with `pip install -r requirements.txt`. |
| `team_3.csv` | Team 3's assigned data. |
| `scale010.npy` | Sample raw BODex grasp file for one mug object at scale variant 010. Holds pregrasp, grasp and squeeze configurations (about 160 grasps) and the path to its scene file. |
| `2412.16490v3.pdf` | Reference research paper |
| `DATA_DICTIONARY.csv` | Definitions of the tables and columns. |
| `team_3_data_dictionary.csv` | Definitions of the variables and the number of unique values. |
| `SOURCE INVENTORY.csv` | Inventory of the source data files. |

### `etl/` (Python scripts)

| File | Description |
|------|-------------|
| `db_connection.py` | Establishes the MySQL connection using locally supplied credentials. |
| `inspect_bodex.py` | Examines original NumPy files, configuration dimensions, source fields and sample records. |
| `validate_bodex.py` | Performs source-level validation of the assigned BODex dataset. |
| `validation_checks.py` | Contains reusable functions for the five required BODex validity checks. |
| `test_validation.py` | Tests the validation functions against a sample original grasp. |
| `prepare_import.py` | Earlier development version used to test source parsing before inserting records into MySQL. |
| `test_database_import.py` | Earlier database insertion test. May require updating to match the final importer. |
| `import_bodex.py` | Main ETL program. Reads source files, validates records, inserts normalized data, records provenance and prevents duplicate imports. |
| `export_data.py` | Generates the six standardized research CSV files from MySQL. |
| `generate_export_sql.py` | Generates the six SQL SELECT statements required for Query H. |
| `verify_exports.py` | Checks exported CSV row counts, column counts and malformed records. |
| `__pycache__/` | Automatically generated Python compiled files (`.pyc`). |

### `schema/` (database definition)

| File | Description |
|------|-------------|
| `schema.sql` | Creates the 20 database tables, primary keys, foreign keys, uniqueness rules and other constraints. |
| `seed_reference_data.sql` | Populates the controlled reference tables with dataset, gripper, metric and validation definitions. |
| `verified_evaluation_limits.sql` | Populates the robotic hand evaluation joint limits. |
| `verified_evaluation_limits.csv` | CSV copy of the verified joint limits, generated alongside the SQL file. |
| `check_schema.sql` | Checks that the database structure and reference information are available. |

### `sql/` (queries and views)

| File | Description |
|------|-------------|
| `queries.sql` | Contains the required Queries A–H and eight additional research queries, I–P. |
| `export_queries.sql` | Contains the six SQL statements used to generate standardized research exports. |
| `validate_database.sql` | Contains 28 validation queries for checking database completeness, consistency and integrity. |
| `views.sql` | Creates the `v_grasp_details` and `v_validity_summary` database views. |
| `test_connection.sql` | Simple SQL script to test the database connection. |

### `docs/` (documentation and supporting files)

| File | Description |
|------|-------------|
| `CS430_Project_Instructions.pdf` | Official project instructions from the course. |
| `CS430_Project_Lecture.pdf` | Course lecture slides for the project. |
| `SHARED_DATABASE_CONTRACT.md` | This project builds a MySQL database of robotic grasping data from BODex, designed to follow the CS 430 Shared Database Contract so it can be combined with the other teams' databases. |
| `ER_Diagram.mwb` | MySQL Workbench model file for the ER diagram. |
| `ER_Diagram.pdf` | PDF export of the ER diagram. |
| `DATA_DICTIONARY.csv` | Definitions of the tables and columns. |
| `team_3_data_dictionary.csv` | Definitions of the variables and the number of unique values. |
| `SOURCE INVENTORY .csv` | Inventory of the source data files. |
| `VALIDATION_LOG.csv` | Log of the validation checks and their results. |
| `validation_report.md` | Written report of the validation findings. |
| `source_validation_results.txt` | Output from the source-level validation (`validate_bodex.py`). (to confirm) |
| `export_verification_results.txt` | Output from the export check (`verify_exports.py`). |
| `original_team_README.md` | The earlier README from the stage 2 database design package. |
| `primary_split.csv` | Train/validation/test split assignments. |
| `sample_allocation.csv` | Sample of the dataset assigned to us. |
| `group_report.md` | Report of research background, data, and database system. |
| `group_contribution.md` | What each member did for this project. |

### `Additional References/` (Extra files for validation testing results)

| File | Description |
|------|-------------|
| `database_validation_results.txt` | Initial population of the database (successful). |
| `export_verification_results.txt` | Results from checking the 6 cvs export files (successful). |
| `float32_validation_results.txt` | Making sure precision is held across the team allocation dataset and the original dataset (successful). |
| `foreign_key_validation_results.txt` | Checking the foreign exist and is normalized correctly (successful). |
| `reproduction_results.txt` | Initial project set up to show reproducibly (limitations). |

### Generated export files

These are produced by `etl/export_data.py`. Can be found in our submission on Brightspace. 

| File | Description |
|------|-------------|
| `export_manifest.csv` | Original object and grasp identifiers, gripper information, metrics, splits and source provenance. |
| `object_properties_export.csv` | Object scales, physical properties and missing-value information. |
| `scene_links_export.csv` | Scene-to-object relationships. Header-only for BODex because actual scene links are not provided. |
| `grasp_validity_export.csv` | Individual validity check outcomes for each grasp. |
| `ingest_runs_export.csv` | Import history, source checksums, parsed and loaded counts, and validation summaries. |
| `grasp_configurations_export.csv` | Pregrasp, grasp and squeeze configurations, including translations, quaternions and joint values. |



