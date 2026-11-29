# CS 430 Shared Database Contract

This file defines the tables, values and export files every team must use, so all eight databases can be combined. If this file and the project document differ, follow this file.

Datasets: ACRONYM, Dex-Net 2.1 and BODex (Shadow, Allegro and LEAP hands). GraspNet-1Billion is no longer used.

You may design your own tables, but your exports must match this file. Use the values in section 4 exactly as written.

## How to use this file

- Build a MySQL database that holds the content of the tables in section 1 (7 reference tables, 13 data tables). You may split or add tables.
- Load the reference tables exactly as listed in section 4.
- Follow the storage rules in section 2 for physical properties, scene links, validity flags and BODex hand configurations.
- Give every data row an `ingest_run_id`. Record every load run and every source file (section 3).
- Follow the ID and modeling rules in section 5. Never merge metrics from different datasets.
- Write at least the eight queries A to H in section 6.
- Write the six export CSV files in section 7. Column names and order must match the templates.
- BODex teams: the object mass is unconfirmed (30 g or 100 g). Do not state a mass for BODex grasps. See section 4.10.

## 1. Essential entities and relationships

Reference tables. Load these rows exactly as listed in section 4.

- `dataset_sources`: one row per dataset, keyed by the dataset code (section 4.1). Holds source version, URL, licence note and retrieval snapshot.
- `grippers`: one row per gripper or hand ID in section 4.5. Do not assume that grippers and hands of different datasets are the same.
- `hand_models`: one row per dexterous hand (section 4.9). Holds the gripper ID it extends, its number of joints, the layout of its configuration vector, its units and its model files.
- `hand_joints`: one row per joint of each hand (section 4.9), in the order of the hand's joint-value array. Holds the joint name and limits from the model files.
- `metric_definitions`: one row per metric name in section 4.2. Holds the source field, meaning, unit, preferred direction, invalid sentinel, the threshold the source documents (if any), whether the source releases only positives, and the evaluation method.
- `simulation_protocols`: one row per documented simulation protocol that may have produced a metric (section 4.10). Holds every parameter as the source states it, and whether this protocol is confirmed to have produced the released labels.
- `validity_checks`: one row per validity check in section 4.7.

Data tables. Every row points to the `ingest_runs` row that loaded it (section 3).

- `objects`: one row per `(dataset, source_object_id)`. Holds source category, geometry reference, and scale and frame when the source gives one value per object.
- `object_physical_properties`: one row per object, source variant and property name (section 2.1). Raw values only, tagged with the source field. Never impute.
- `asset_files`: one row per file or external path. Holds kind (section 4.6), original location, relative storage path, checksum and access status.
- `grasps`: the source-scoped grasp key (section 4.8), object, gripper ID, pose representation, original frame, distance unit, and the observation the grasp was defined on (if any). You may keep full numeric matrices as validated JSON or as a linked Parquet/NPY asset, if you document how to rebuild them.
- `grasp_configurations`: BODex (`floating_hand_qpos`) grasps only. Exactly three rows per grasp, one per stage: `pregrasp`, `grasp` and `squeeze` (section 2.4). Each row holds the hand root pose and one JSON array of joint values. The array length must equal the number of `hand_joints` rows for the grasp's hand.
- `grasp_metrics`: one row per `(grasp, metric)` value. Holds the original scalar as written in the source, and its value state.
- `grasp_validity_flags`: one row per grasp, validity check and (for scene-specific checks) scene. See section 2.3.
- `scenes`: one row per Dex-Net 2.1 pile.
- `scene_objects`: one row per object in a pile.
- `observations`: one row per Dex-Net 2.1 datapoint (subset, tensor file number and row index), with the path to its depth asset.
- `split_assignments`: one row per object. Store the primary split (`train`, `val` or `test`) and `split_origin` exactly as the instructor gave them. The primary split is object-level 80/10/10, and every grasp follows its object. For BODex, also store `source_official_split`, the source's own object-level `train` or `test`. It never replaces the primary split.
- `ingest_runs` and `ingest_run_files`: one row per load run, and one row per source file the run read, with its checksum (section 3).

## 2. Content rules for the new fields

### 2.1 Physical properties (mass, density, friction)

Store only values that are in the source file. Use `object_physical_properties`. Columns: `property_name`, the raw value, `unit`, `unit_status`, `value_state`, `source_field` (the exact key or path in the source file), the source file and the ingest run.

- Every object gets a `mass`, `density` and `friction` row for every source variant, even when the source has no value.
- If the source has no value, store NULL and set `value_state = 'not_provided_by_source'`.
- If the source's simulation sets one value for every object, store NULL and set `value_state = 'set_by_protocol'`. Put the value in `simulation_protocols`, not in the object row.
- Never fill a value from another dataset, a default, an average or a simulator configuration.
- Fill `unit` only if the source documents it (`unit_status = 'source_documented'`). Otherwise set `unit` to NULL and `unit_status = 'not_stated_in_source'`. Do not assume SI units.

ACRONYM:

- Each HDF5 file has `object/mass`, `object/density` and `object/friction`. It also has `object/scale`, `object/volume`, `object/com` and `object/inertia`.
- No units are stated. Use `unit_status = 'not_stated_in_source'`.
- Mass and volume depend on scale, and one mesh hash can have several HDF5 files at different scales. Store properties per HDF5 file: `source_variant_id` is the file name without `.h5`.
- `object/density` is 150.0 and `object/friction` is 1.0 in every file. These are simulation settings, not measurements. Store them as given. Do not call them measured.

Dex-Net 2.1:

- There is no per-object mass, density or friction. `source_variant_id` is the empty string.
- `config.yaml` sets `friction_coef: 0.5` (with `sigma_friction_coef: 0.1`) for the robust epsilon metric. Record it in `metric_definitions`. It is not an object property.

BODex:

- The grasp files and object assets have no per-object mass, density or friction. The simulation that filtered the grasps used the same mass and friction for every object (section 4.10). Density comes from that mass.
- Store `mass`, `density` and `friction` as NULL with `value_state = 'set_by_protocol'`, `source_field` NULL and `unit_status = 'not_stated_in_source'`.
- Which mass was used (30 g or 100 g) is unconfirmed.
- The `mass` field in `info/simplified.json` is a normalized volume at density 1, not a mass. Do not store it as `mass`.
- Store BODex objects per scale file. `source_variant_id` is `scale006`, `scale008`, `scale010` or `scale012`.
- Give each variant a `scale` row. `value_json` is the `scale` array from `scene_cfg/<code>/floating/<variant>.npy` (for example `[0.06, 0.06, 0.06]`). `value` is its first element. `unit` is NULL, `unit_status = 'not_stated_in_source'`, `source_field = 'scene.<code>.scale'`. The scale multiplies a mesh normalized to a 2 m bounding-box diagonal.

### 2.2 Links to scenes, piles and images

Dex-Net 2.1. Each datapoint is one planar grasp on one depth image.

- The pile is a scene. `source_scene_id` is `<subset>:pile_<pile_id>`, using the value in `pile_ids`. Example: `dexnet_2.1_eps_10:pile_42`.
- The datapoint is an observation. `source_observation_ref` is `<subset>:<file_number>:<row_index>`. Example: `dexnet_2.1_eps_10:00002:478`.
- Store `tensor_file_number`, `tensor_row_index` and `traj_id` in their own columns.
- `grasps.observation_id` is required.
- `scene_objects` lists only objects grasped in at least one datapoint of the pile (`membership_basis = 'grasped_in_datapoint'`).
- Do not split the keys of `pile_id_mappings.json` into object keys. Some keys contain underscores, so the split is ambiguous.

ACRONYM and BODex have no scenes or images in the files we use. BODex floating-hand grasps are defined on one object alone. Set the scene and observation columns to NULL. The BODex scene configuration file (`scene_cfg/<code>/floating/<variant>.npy`) is an asset (`asset_kind = 'npy'`), not a scene.

Primary splits apply to objects and their grasps. A Dex-Net pile can hold objects from different primary splits, so depth images are not split-pure.

### 2.3 Validity data

Validity data is a per-grasp flag that says whether the grasp passes a named check. Store it in `grasp_validity_flags`, apart from the quality metrics.

- A flag never becomes a metric value.
- A metric value is never changed because of a flag.
- A grasp that fails a check stays in the database with its metrics unchanged.

Each flag row has `check_code` (section 4.7), `scene_id` (only for scene-specific checks, otherwise NULL), `source_value` (the raw source value as text, NULL for load-time checks), `passed` (TRUE or FALSE) and the ingest run.

- None of the three datasets documents a per-grasp validity flag. The Dex-Net 2.1 field `grasp_collision_metrics` is undocumented, so store it as a metric with direction `none`, not as a flag.
- Your import computes the load-time checks for every loaded grasp: `load_pose_finite` (all grasps), `load_rotation_orthonormal` (ACRONYM 6-DoF grasps), `load_planar_params_complete` (Dex-Net planar grasps), and the four BODex checks `bodex_quat_unit_norm`, `bodex_squeeze_identity`, `bodex_joints_within_mjcf_limits` and `bodex_scene_path_matches_file` (section 4.7).
- Compute numeric checks in double precision (MySQL `DOUBLE`, Python `float`/`numpy.float64`) from the stored values, with the tolerance in section 4.7.
- The joint-array length is not a flag. Your import must reject a configuration whose array length differs from its hand's joint count. The reference DDL does this with a trigger.
- Dataset-level checks (row counts, duplicates, referential integrity) go in the validation log, not in this table.

### 2.4 Dexterous-hand configurations (BODex)

Each BODex grasp is one row of one source file: `bodex_<hand>/succ_collect/<code>/floating/<variant>.npy`. The file has three float32 arrays with one row per grasp: `pregrasp_qpos`, `grasp_qpos` and `squeeze_qpos`. Each array is 7 + number of joints wide (29 for Shadow, 23 for Allegro and LEAP). The file also has the string `scene_path`.

Store one `grasp_configurations` row per grasp and stage (`stage` = `pregrasp`, `grasp`, `squeeze`), taken row for row from the matching array:

- `root_tx`, `root_ty`, `root_tz` = columns 0-2. Hand root position in metres, in the object frame. BODex puts the object at the identity pose `[0, 0, 0, 1, 0, 0, 0]`.
- `root_qw`, `root_qx`, `root_qy`, `root_qz` = columns 3-6. Hand root orientation as a unit quaternion, w first (w, x, y, z), relative to the object frame. Do not reorder to (x, y, z, w).
- `joint_values` = columns 7 onward, as one JSON array of numbers in radians, in the order of `hand_joints.joint_index` (the MuJoCo MJCF order). Never one row per joint. Never reorder.

q and -q are the same rotation. Compare orientations with |q1 · q2|, not component by component.

Example: the three rows for grasp `shadow:scale006:17` all come from row 17 of the source file.

| `stage` | source array | `root_tx`, `root_ty`, `root_tz` | `root_qw`, `root_qx`, `root_qy`, `root_qz` | `joint_values` |
|---|---|---|---|---|
| `pregrasp` | `pregrasp_qpos` | columns 0-2 | columns 3-6 | JSON array of 22 numbers (columns 7-28) |
| `grasp` | `grasp_qpos` | columns 0-2 | columns 3-6 | JSON array of 22 numbers (columns 7-28) |
| `squeeze` | `squeeze_qpos` | columns 0-2 | columns 3-6 | JSON array of 22 numbers (columns 7-28) |

Do not round source values.

- The arrays are float32. Send each value to MySQL as the exact double of that float32. In Python: `array.astype(numpy.float64).tolist()`, written with `json.dumps` or as query parameters. Use `DOUBLE` columns and JSON numbers.
- MySQL's JSON parser may store a joint value one unit in the last place away from that double. This is fine. Converting the stored value back to float32 gives the source value exactly. Test round trips at float32 precision.
- Do not use `FLOAT` columns in the shared schema. If you do, use `CAST(column AS DOUBLE)` in every check and comparison. A plain `SELECT` of a `FLOAT` shows only about 6 significant digits.

Store the squeeze stage as published, even though it can be derived (squeeze joints = 2 x grasp joints - pre-grasp joints; squeeze root = grasp root). The check `bodex_squeeze_identity` records whether it holds.

In `grasps`, set `grasps.pose_representation = 'floating_hand_qpos'`, `pose_from_frame = 'hand_root'`, `pose_to_frame = 'object'`, `translation_unit = 'm'` and `pose_matrix_json` NULL. The BODex files do not state the unit. Metres follows from the MuJoCo models.

BODex releases only grasps that passed its simulation test (positives only). The files have no failed grasps, energies, contact points or per-grasp object poses.

## 3. Row-level provenance

- Every row of `objects`, `object_physical_properties`, `asset_files`, `grasps`, `grasp_configurations`, `grasp_metrics`, `grasp_validity_flags`, `scenes`, `scene_objects`, `observations` and `split_assignments` has a non-null `ingest_run_id` that references `ingest_runs`.
- `ingest_run_id` is a UUID (version 4, lowercase, 36 characters). Your import script generates it at the start of each run. Do not use AUTO_INCREMENT numbers. They collide when the eight databases are merged.
- `ingest_runs` records `script_name`, `script_version` (a git commit hash or release tag), `started_at_utc` and `finished_at_utc` (UTC, ISO 8601), the MySQL version, rows parsed, loaded and rejected, and a validation summary.
- `ingest_run_files` records, for every source file the run read, its relative path, SHA-256 and size in bytes. A row's own source file is `grasps.source_file_relpath`, `object_physical_properties.source_file_relpath` or the asset it references.
- For BODex, list the four downloaded archives with their SHA-256 (section 4.1). Also list every `.npy` file read from them, with paths relative to the unpacked archive root. Example: `bodex_shadow/succ_collect/<code>/floating/scale006.npy`.
- A rerun that loads the same rows must leave them unchanged (idempotent). It records a new run with its row counts and creates no duplicate natural keys.

## 4. Controlled vocabularies

Use these values exactly (lowercase, case-sensitive). A value that is not listed here needs a contract change.

### 4.1 Dataset codes

| `dataset_code` (export `source_name`) | `source_version` | Source |
|---|---|---|
| `acronym` | `acronym.tar.gz` | ACRONYM grasp archive (NVIDIA) |
| `dexnet21` | `dexnet_2.1.zip` | Dex-Net 2.1 bin-picking datasets (UC Berkeley AUTOLAB) |
| `bodex` | `bodex_hf_7f25e59b` | BODex floating-hand grasps (Chen et al., ICRA 2025), Hugging Face dataset `JiayiChenPKU/BODex` at revision `7f25e59b111ef3405aea242199ec3e07f2965c13`: `synthesized_grasps/shadow.tar.gz` (365,626,606 bytes, SHA-256 `d92b17d73bf68f8b0d1dd8f879a07e37414ea337125a22d7d29258935384dc87`), `synthesized_grasps/allegro.tar.gz` (317,751,795 bytes, `c77ecd237864d1d4dd5729398d2f8589c08b43f98ce8bf8fa37977fdcdb49be7`), `synthesized_grasps/leap.tar.gz` (321,743,554 bytes, `2cec61995e612cdff83ca927908983bcce02ad301d8a64afbac0fa40824cc28a`) and `object_assets/DGN_2k_processed.tar.gz` (547,813,178 bytes, `4104b81bc5c01b458ad66be37b45f8e0a6d79c07258908cdc2a438c0119132ec`) |

### 4.2 Metric names

| `metric_name` | Dataset | Source field | Meaning | Unit | `preferred_direction` | Invalid sentinel | Threshold (metadata) |
|---|---|---|---|---|---|---|---|
| `acronym_object_in_gripper` | acronym | `grasps/qualities/flex/object_in_gripper` | Simulated (FleX) outcome: 1 = object still in the gripper, 0 = not | none | `binary` | none | none |
| `acronym_object_motion_during_closing_linear` | acronym | `grasps/qualities/flex/object_motion_during_closing_linear` | Simulated object motion while closing (as named in the source) | not stated in source | `none` | none | none |
| `acronym_object_motion_during_closing_angular` | acronym | `grasps/qualities/flex/object_motion_during_closing_angular` | As above, angular | not stated in source | `none` | none | none |
| `acronym_object_motion_during_shaking_linear` | acronym | `grasps/qualities/flex/object_motion_during_shaking_linear` | Simulated object motion while shaking (as named in the source) | not stated in source | `none` | none | none |
| `acronym_object_motion_during_shaking_angular` | acronym | `grasps/qualities/flex/object_motion_during_shaking_angular` | As above, angular | not stated in source | `none` | none | none |
| `dexnet21_supervisor_label` | dexnet21 | `labels` | 1 = the grasp was planned by the Dex-Net 2.0 algorithmic supervisor, 0 = random antipodal grasp. **Not** a success label | none | `binary` | none | none |
| `dexnet21_robust_epsilon` | dexnet21 | `grasp_metrics` | Robust epsilon metric from the Dex-Net 2.0 graphical model (`config.yaml`: `robust_ferrari_canny`, `friction_coef: 0.5`) | not stated in source | `higher` | none | 0.002 (README: threshold to generate 0-1 labels) |
| `dexnet21_grasp_collision_metrics` | dexnet21 | `grasp_collision_metrics` | Undocumented in the source README; store the raw value only | unknown | `none` | none | none |
| `bodex_sim_pass_6dir` | bodex | presence of the grasp in `succ_collect/<code>/floating/<variant>.npy` (the files contain no metric field) | 1 = the grasp is in the released BODex success set. In the authors' MuJoCo test it held the object within 5 cm and 15 degrees under a force or gravity applied in each of six directions (protocol: section 4.10; **object mass unconfirmed**). **Positives only**: failed grasps were not released, so every stored value is 1 | none | `binary` | none | none |

`preferred_direction` values: `higher`, `lower`, `binary` (two-valued label, no better direction implied), `none` (undocumented or not a quality measure).

The threshold is metadata in `metric_definitions`. Do not store thresholded labels as extra metrics.

`metric_definitions.positives_only` is TRUE for `bodex_sim_pass_6dir` and FALSE for every other metric. For a positives-only metric:

- Store the value `1` for every grasp (`value_state = 'present'`). Never add `0` rows for grasps that are not in the files.
- Do not compute or report a success rate, a pass percentage or a negative/positive ratio from it.
- Never merge it with `acronym_object_in_gripper`, `dexnet21_supervisor_label` or any other metric into a combined "success", "quality" or "probability" column, average, ranking or training label. The tests differ in simulator, hand, procedure and object mass.

### 4.3 Pose representations

- `6dof_se3`: a rigid 6-DoF gripper pose (ACRONYM `grasps/transforms`).
- `planar_image`: Dex-Net 2.1 `hand_poses` (pixel row, pixel column, depth in meters, axis angle in radians, approach angle in radians, width in pixels), relative to the datapoint's depth image. Never convert it to `6dof_se3` or compare it with `6dof_se3`.
- `floating_hand_qpos`: a BODex floating-hand configuration, stored in `grasp_configurations` as three stages. Each stage has the hand root position (metres, object frame), the root orientation as a unit quaternion with w first (w, x, y, z) relative to the object frame, and the joint angles in radians in `hand_joints` order (section 2.4). Never convert it to `6dof_se3` or `planar_image`, or compare it with them. A hand root pose is not a gripper pose.

### 4.4 Splits

- `split`: `train`, `val`, `test`.
- `split_origin`: `primary_object_split_v1`.
- `source_official_split` (BODex objects only, in `split_assignments`): `train` or `test`. Copy it unchanged from `DGN_2k/valid_split/train.json` and `test.json` (1,918 and 479 object codes). Leave it empty or NULL for every other dataset.

### 4.5 Gripper IDs

| `gripper_id` | Dataset | Source evidence | Type |
|---|---|---|---|
| `franka_panda` | acronym | HDF5 `gripper/type = panda`; `gripper/configuration` holds the source value (unit not stated) | parallel jaw |
| `yumi_5cm` | dexnet21 | README: 5 cm width, custom ABB YuMi grippers; `config.yaml`: `gripper: yumi_metal_spline` | parallel jaw |
| `bodex_shadow_right` | bodex | Shadow right hand, MJCF `assets/hand/shadow/right_hand.xml` of DexGraspBench `d9ea6cf` (MuJoCo Menagerie `shadow_hand`, `9da3f77`); 22 joints | dexterous hand |
| `bodex_allegro_right` | bodex | Allegro right hand, MJCF `assets/hand/allegro/right_hand.xml` of DexGraspBench `d9ea6cf` (Menagerie `wonik_allegro`); 16 joints | dexterous hand |
| `bodex_leap_right` | bodex | LEAP right hand, MJCF `assets/hand/leap/right_hand.xml` of DexGraspBench `d9ea6cf` (includes Menagerie `leap_hand/right_hand.xml`, `9da3f77`); 16 joints | dexterous hand |

Every grasp row and every export row uses one of these IDs, never a local number. Every dexterous-hand ID (`gripper_type = 'dexterous_hand'`) has exactly one `hand_models` row. Parallel-jaw IDs have none.

### 4.6 Other value lists

- `gripper_type` (the Type column of section 4.5): `parallel_jaw`, `dexterous_hand`.
- `asset_kind`: `archive`, `hdf5`, `npz`, `npy`, `mesh`, `sdf`, `urdf`, `mjcf`, `rgb`, `depth`, `pointcloud`, `camera_metadata`, `config`, `readme`.
- `access_status`: `available`, `not_downloaded`, `missing`, `restricted`.
- Metric `value_state`: `present`, `invalid_sentinel`, `not_applicable`, `unknown`, `unavailable`.
- Property `value_state`: `present`, `not_provided_by_source`, `set_by_protocol`, `unavailable`, `unknown`.
  - `set_by_protocol`: the source has no per-object value, and its simulation protocol sets one value for all objects (recorded in `simulation_protocols`).
  - `unavailable`: the source has the value but the file could not be read.
- `unit_status`: `source_documented`, `not_stated_in_source`.
- `property_name`: required `mass`, `density`, `friction`. Optional `scale` (ACRONYM, BODex), `volume`, `center_of_mass`, `inertia` (ACRONYM). Put vectors and matrices in `value_json`.
- `config_stage`: `pregrasp`, `grasp`, `squeeze`.
- `scene_kind`: `dexnet21_pile`.
- `membership_basis`: `grasped_in_datapoint` (Dex-Net 2.1).
- `camera`: `dexnet21_rendered` (Dex-Net 2.1 depth images, rendered with the parameters of a Primesense Carmine 1.08).
- `protocol_role`: `paper` (as described in the publication), `code_main`, `code_baseline` (as set in the named code branch and commit).
- `mass_status`: `confirmed`, `unconfirmed`. Says whether this protocol's object mass is confirmed to be the one used to produce the released labels.

### 4.7 Validity checks

| `check_code` | Dataset | Origin | Scene-specific | `passed = FALSE` when |
|---|---|---|---|---|
| `load_pose_finite` | all | load_time | no | any pose number (for BODex: any number of any of the three stages) is NaN or infinite |
| `load_rotation_orthonormal` | acronym | load_time | no | the 3x3 rotation R has max abs(R^T R - I) > 1e-4 or abs(det(R) - 1) > 1e-4 |
| `load_planar_params_complete` | dexnet21 | load_time | no | any of the six `hand_poses` values is missing |
| `bodex_quat_unit_norm` | bodex | load_time | no | for any stage, abs(sqrt(qw^2 + qx^2 + qy^2 + qz^2) - 1) > 1e-4 |
| `bodex_squeeze_identity` | bodex | load_time | no | the squeeze root differs from the grasp root in any of its 7 numbers, or any squeeze joint differs from 2 x grasp - pregrasp of the same joint by more than 1e-6 rad (computed in DOUBLE) |
| `bodex_joints_within_mjcf_limits` | bodex | load_time | no | any pre-grasp or grasp joint value lies outside [`mjcf_lower_rad` - 1e-6, `mjcf_upper_rad` + 1e-6] of its `hand_joints` row. Squeeze values are not checked: the squeeze stage is a control target that can lie past the limits |
| `bodex_scene_path_matches_file` | bodex | load_time | no | the file's `scene_path` is not `assets/object/DGN_2k/scene_cfg/<code>/floating/<variant>.npy` for the file's own object code and scale variant |

A failed BODex check does not remove the grasp or change its metric. The flag only records the result.

`bodex_joints_within_mjcf_limits` is expected to fail for some LEAP grasps. Joint `th_mcp` goes below its MJCF lower limit of -0.47 rad. It stays inside the -1.2 rad limit of the model used for synthesis.

### 4.8 Source IDs

- `source_object_id`:
  - ACRONYM: the mesh hash.
  - Dex-Net 2.1: the `grasped_obj_keys` value.
  - BODex: the object code, which is the folder name under `succ_collect/` (for example `core_bottle_523cddb320608c09a37f3fc191551700`).
- `source_grasp_id`:
  - ACRONYM: `<HDF5 file name without .h5>:<row index in grasps/transforms>`.
  - Dex-Net 2.1: `<subset>:<file_number>:<row_index>`.
  - BODex: `<hand>:<variant>:<row_index>`. `<hand>` is `shadow`, `allegro` or `leap`. `<variant>` is the file name without `.npy`. `<row_index>` is the 0-based row of the three qpos arrays. Example: `shadow:scale006:17`.
  - Row indexes are 0-based. `file_number` keeps its five digits.
- The global key of an object or grasp is the dataset code plus these source IDs.
- A BODex `core_` code and a `sem_` code can share one ShapeNet model ID (112 pairs). They are different objects. Keep their own IDs. Each pair stays on one team and in one split.
- A BODex code and an ACRONYM mesh hash with the same ShapeNet ID may or may not hold the same geometry. This is unconfirmed. Never merge them into one object.

### 4.9 Hand models and joints

`hand_models` has one row per `dexterous_hand` gripper ID. Columns: `gripper_id`, `n_joints`, `config_width` (7 + `n_joints`), `root_layout` = `tx,ty,tz,qw,qx,qy,qz`, `translation_unit` = `m`, `angle_unit` = `rad`, `quaternion_order` = `wxyz`, `model_file`, `model_commit`, `menagerie_commit`, `synthesis_model_file`, `notes`.

| `gripper_id` | `n_joints` | `config_width` | `model_file` (DexGraspBench `d9ea6cf282de1f463c20fa54b4f68d7025bad40e`) | `synthesis_model_file` (BODex `06b9a3c90870d33bde9d6c665d4ed2819471407e`) |
|---|---|---|---|---|
| `bodex_shadow_right` | 22 | 29 | `assets/hand/shadow/right_hand.xml` | `src/curobo/content/assets/robot/shadow_hand/right_sim.urdf` |
| `bodex_allegro_right` | 16 | 23 | `assets/hand/allegro/right_hand.xml` | `src/curobo/content/assets/robot/allegro_description/allegro_hand_description_right.urdf` |
| `bodex_leap_right` | 16 | 23 | `assets/hand/leap/right_hand.xml` | `src/curobo/content/assets/robot/leap_description/urdf/leap_hand_simplified.urdf` |

`hand_joints` has one row per joint. Columns: `gripper_id`, `joint_index` (0-based position in `joint_values`; source qpos column = 7 + `joint_index`), `joint_name` (MJCF name), `mjcf_lower_rad`, `mjcf_upper_rad`, `synthesis_joint_name`, `synthesis_lower_rad`, `synthesis_upper_rad`, `synthesis_alias_status` (`same_name` or `inferred`). The rows come with the reference DDL (`fusion_reference_ddl.sql`). Joint names:

| Hand | `joint_index` 0 to n-1: `joint_name` |
|---|---|
| `bodex_shadow_right` | 0-3 `rh_FFJ4`, `rh_FFJ3`, `rh_FFJ2`, `rh_FFJ1`; 4-7 `rh_MFJ4`..`rh_MFJ1`; 8-11 `rh_RFJ4`..`rh_RFJ1`; 12-16 `rh_LFJ5`, `rh_LFJ4`..`rh_LFJ1`; 17-21 `rh_THJ5`, `rh_THJ4`, `rh_THJ3`, `rh_THJ2`, `rh_THJ1` |
| `bodex_allegro_right` | 0-3 `ffj0`..`ffj3`; 4-7 `mfj0`..`mfj3`; 8-11 `rfj0`..`rfj3`; 12-15 `thj0`..`thj3` |
| `bodex_leap_right` | 0-3 `if_mcp`, `if_rot`, `if_pip`, `if_dip`; 4-7 `mf_mcp`, `mf_rot`, `mf_pip`, `mf_dip`; 8-11 `rf_*` (same order); 12-15 `th_cmc`, `th_axl`, `th_mcp`, `th_ipl` |

- Shadow: in the MJCF model, joints J2 and J1 of each finger are coupled by a tendon.
- LEAP: the synthesis URDF and the MJCF model disagree on the limits of `th_axl` and `th_mcp`. Check against the MJCF limits (section 4.7).
- Allegro and LEAP: the URDF aliases are inferred from the model tree and limits.

### 4.10 Simulation protocols

`simulation_protocols` holds one row per protocol below. Columns: `protocol_id`, `dataset_code`, `metric_name`, `protocol_role`, `source_reference`, `simulator`, `object_mass_kg`, `mass_status`, `gravity_mode`, `n_directions`, `hold_duration_s`, `trans_threshold_m`, `angle_threshold_deg`, `friction_tangential`, `friction_torsional`, `max_initial_penetration_m`, `timestep_s`, `notes`. Each value is as the named source states it.

| `protocol_id` | `protocol_role` | Source | Object mass | Gravity / force | Hold | Thresholds | Friction | `mass_status` |
|---|---|---|---|---|---|---|---|---|
| `bodex_fc_paper` | `paper` | BODex paper, arXiv 2412.16490 (v1-v3), Section V | 0.03 kg | gravity 9.8 m/s^2 applied in each of 6 directions | "more than 3 s" (stored as 3.0) | 0.05 m, 15 deg | 0.6 / 0.02 | `unconfirmed` |
| `dexgraspbench_fc_main_d9ea6cf` | `code_main` | DexGraspBench `main` @ `d9ea6cf`, `config/task/eval.yaml` | 0.1 kg | gravity disabled; external force 10 m/s^2 x mass in each of 6 directions | 2.0 s per direction | 0.05 m, 15 deg; initial penetration <= 0.01 m | 0.6 / 0.02 | `unconfirmed` |
| `dexgraspbench_fc_baseline_9c961a4` | `code_baseline` | DexGraspBench `baseline` @ `9c961a4`, `config/task/eval.yaml` | 0.03 kg | as `main` | 2.0 s per direction | as `main` | 0.6 / 0.02 | `unconfirmed` |

Which mass produced the released BODex labels is unconfirmed: 0.03 kg in the paper, 0.1 kg in the current code. Store all three protocol rows as listed. Do not state a mass for BODex grasps in your report.

## 5. Identifier, provenance and modeling rules

1. Keep `dataset_code + source_object_id`. A category name alone does not identify an object.
2. Keep the source grasp index or key (section 4.8), even if you also generate surrogate IDs.
3. Keep each metric's original definition. Do not turn metrics into a common "quality", "force closure probability" or "success". Never merge `bodex_sim_pass_6dir` with any other metric or use it for a success rate.
4. An object property set by a simulation protocol is NULL with `value_state = 'set_by_protocol'`. Record the protocol value once, in `simulation_protocols`.
5. Record coordinate frames, transform direction, handedness (when known) and units. Mark them unknown if the source does not document them. BODex quaternions are w first, translations are in metres and angles in radians, all in the object frame.
6. Keep mesh, RGB-D, NPZ, NPY and HDF5 arrays in file storage, not in large MySQL BLOB columns. Store BODex joint values as one JSON array per configuration stage.
7. Store relative asset paths and SHA-256 where available. Never require an absolute path from a student's laptop.
8. Keep NULL distinct from 0, not applicable, unknown and unavailable. Never impute physical properties.
9. The instructor assigns splits per source object, and every grasp inherits its object's split. Record the assignment. Never create, recompute or change splits.
10. Your ingest must be repeatable and idempotent. It must fail on duplicate source IDs and tag every row with its ingest run.
11. Surrogate keys (AUTO_INCREMENT) stay inside your team's database. Exports carry only natural keys, controlled values and ingest-run UUIDs.
12. Store numeric source values without rounding. Run numeric checks in double precision (section 2.4).

## 6. Minimum required query demonstrations

A. Count distinct objects and grasps by dataset.  
B. Join dataset, object, gripper and grasp tables.  
C. Retrieve candidate grasps for one original object ID with its mesh path. For Dex-Net 2.1, also return its depth-image observation. For BODex, also return its three configuration stages.  
D. Aggregate values within one named metric definition. Do not average across metrics.  
E. Find missing coordinate units, unknown frames, and physical properties with no value or no stated unit (including `set_by_protocol` rows).  
F. Find duplicate natural keys, rows without a valid ingest run, and BODex grasps that do not have exactly three configuration stages.  
G. Report validity-check outcomes per check code from the validity flags (for example, BODex grasps outside the MJCF joint limits per hand). Keep them separate from the metric values.  
H. Produce the six export files (section 7) with reconstructible asset references, documented original metric fields and ingest-run lineage.

## 7. Research export format

All files are UTF-8 CSV with a header row and comma separators. An empty field means NULL. Column order is fixed.

The header rows are in these template files: `RESEARCH_EXPORT_MANIFEST_TEMPLATE.csv`, `RESEARCH_EXPORT_OBJECT_PROPERTIES_TEMPLATE.csv`, `RESEARCH_EXPORT_SCENE_LINKS_TEMPLATE.csv`, `RESEARCH_EXPORT_GRASP_VALIDITY_TEMPLATE.csv`, `RESEARCH_EXPORT_INGEST_RUNS_TEMPLATE.csv` and `RESEARCH_EXPORT_GRASP_CONFIGURATIONS_TEMPLATE.csv`.

Write numbers without rounding. Use Python `repr` of a double, or MySQL's default text form of a `DOUBLE` or JSON value. Do not round for display.

**7.1 `export_manifest.csv`** (grasp-metric rows, 25 columns)

`source_name,source_version,source_object_id,source_grasp_id,gripper_id,mesh_relpath,grasp_pose_relpath_or_json,pose_representation,pose_from_frame,pose_to_frame,translation_unit,metric_name,metric_value,metric_unit,metric_direction,metric_invalid_flag,metric_value_state,source_file_relpath,source_file_sha256,source_scene_id,source_observation_ref,split,split_origin,source_official_split,ingest_run_id`

This file has one row per grasp and metric, so a grasp appears once for each of its metrics. The row count is not the number of unique grasps.

- `source_scene_id` and `source_observation_ref` are filled for Dex-Net 2.1 rows only (pile and datapoint).
- For BODex rows, `grasp_pose_relpath_or_json` is `grasp_configurations_export.csv` (it holds the three stages, keyed by `source_grasp_id`) and `mesh_relpath` is `DGN_2k/processed_data/<code>/mesh/simplified.obj`.
- `source_official_split` is BODex's own `train` or `test`. It is empty for other datasets.

**7.2 `object_properties_export.csv`** (14 columns)

`source_name,source_version,source_object_id,source_variant_id,property_name,value,value_json,unit,unit_status,value_state,source_field,source_file_relpath,source_file_sha256,ingest_run_id`

**7.3 `scene_links_export.csv`** (one row per object in a Dex-Net 2.1 pile, 9 columns)

`source_name,source_version,source_scene_id,scene_kind,source_official_split,source_object_id,source_object_index,membership_basis,ingest_run_id`

`source_official_split` and `source_object_index` are always empty in Version 1.1. Keep the columns.

**7.4 `grasp_validity_export.csv`** (10 columns)

`source_name,source_version,source_object_id,source_grasp_id,check_code,check_origin,source_scene_id,source_value,passed,ingest_run_id`

**7.5 `ingest_runs_export.csv`** (one row per run and source file, 13 columns)

`ingest_run_id,script_name,script_version,started_at_utc,finished_at_utc,mysql_version,source_file_relpath,source_file_sha256,source_file_bytes,rows_parsed,rows_loaded,rows_rejected,validation_summary`

**7.6 `grasp_configurations_export.csv`** (one row per BODex grasp and stage, 16 columns; empty except for BODex teams)

`source_name,source_version,source_object_id,source_grasp_id,gripper_id,stage,root_tx,root_ty,root_tz,root_qw,root_qx,root_qy,root_qz,joint_values_json,source_file_relpath,ingest_run_id`

`joint_values_json` is the JSON array exactly as stored (radians, `hand_joints` order), quoted as one CSV field. Each BODex grasp has exactly three rows (`pregrasp`, `grasp`, `squeeze`).

In every export file:

- `split` and `split_origin` are the instructor-provided primary split of the row's object (`train`, `val` or `test`).
- `gripper_id` is a section 4.5 ID.
- `passed` is `true` or `false`.

## 8. Versioning and change log

Later changes will be issued as v1.2 and later, each with a dated entry in this table. Build against the latest version.

| Version | Date | Change |
|---|---|---|
| v1.0 | October 29, 2026 | Initial release. |
| v1.1 | November 2, 2026 | BODex replaces GraspNet-1Billion. Added dataset `bodex`, metric `bodex_sim_pass_6dir` and the `positives_only` attribute, pose representation `floating_hand_qpos`, the three BODex hand IDs, tables `hand_models`, `hand_joints`, `simulation_protocols` and `grasp_configurations`, four BODex validity checks, and `grasp_configurations_export.csv`. Removed dataset `graspnet1b`, metric `graspnet1b_raw_min_friction_coefficient`, gripper `graspnet_parallel_jaw`, checks `graspnet1b_score_invalid`, `graspnet1b_model_collision` and `graspnet1b_scene_collision`, scene kind `graspnet1b_scene`, membership basis `source_object_list`, and cameras `realsense` and `kinect`. ACRONYM and Dex-Net 2.1 are unchanged. |
| v1.1 | November 28, 2026 | Published as a separate file, in plain language. No requirements changed. |
