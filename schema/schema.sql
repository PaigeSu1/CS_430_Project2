-- Team 3 BODex, contract v1.1 logical design; MySQL 8.0.29+ / 8.4
-- Non-destructive schema creation; no data loaded here.
CREATE DATABASE IF NOT EXISTS cs430_team3 CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE cs430_team3;

CREATE TABLE IF NOT EXISTS `dataset_sources` (
    `dataset_code` VARCHAR(16) PRIMARY KEY,
    `source_version` VARCHAR(255) NOT NULL,
    `source_url` TEXT NOT NULL,
    `license_note` TEXT NOT NULL,
    `retrieval_snapshot` VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `grippers` (
    `gripper_id` VARCHAR(40) PRIMARY KEY,
    `dataset_code` VARCHAR(16) NOT NULL,
    `gripper_name` VARCHAR(255) NOT NULL,
    `gripper_type` ENUM('parallel_jaw','dexterous_hand') NOT NULL,
    `source_evidence` TEXT NOT NULL,
    FOREIGN KEY (dataset_code) REFERENCES dataset_sources(dataset_code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `hand_models` (
    `gripper_id` VARCHAR(40) PRIMARY KEY,
    `n_joints` TINYINT UNSIGNED NOT NULL,
    `config_width` TINYINT UNSIGNED NOT NULL,
    `root_layout` VARCHAR(32) NOT NULL,
    `translation_unit` VARCHAR(8) NOT NULL,
    `angle_unit` VARCHAR(8) NOT NULL,
    `quaternion_order` CHAR(4) NOT NULL,
    `mjcf_model_file` VARCHAR(512) NOT NULL,
    `mjcf_commit` VARCHAR(40) NOT NULL,
    `synthesis_model_file` VARCHAR(512),
    `synthesis_revision` VARCHAR(40),
    `reference_note` TEXT NOT NULL,
    FOREIGN KEY (gripper_id) REFERENCES grippers(gripper_id),
    CHECK (config_width = 7 + n_joints),
    CHECK (n_joints IN (16,22))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `hand_joints` (
    `gripper_id` VARCHAR(40) NOT NULL,
    `joint_index` TINYINT UNSIGNED NOT NULL,
    `joint_name` VARCHAR(64) NOT NULL,
    `mjcf_lower_rad` DOUBLE,
    `mjcf_upper_rad` DOUBLE,
    `synthesis_joint_name` VARCHAR(64),
    `synthesis_lower_rad` DOUBLE,
    `synthesis_upper_rad` DOUBLE,
    `reference_note` TEXT NOT NULL,
    PRIMARY KEY (gripper_id,joint_index),
    UNIQUE (gripper_id,joint_name),
    FOREIGN KEY (gripper_id) REFERENCES hand_models(gripper_id),
    CHECK (joint_index < 22),
    CHECK (mjcf_lower_rad <= mjcf_upper_rad),
    CHECK (synthesis_lower_rad <= synthesis_upper_rad),
    CHECK ((mjcf_lower_rad IS NULL) = (mjcf_upper_rad IS NULL)),
    CHECK ((synthesis_lower_rad IS NULL) = (synthesis_upper_rad IS NULL))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `metric_definitions` (
    `metric_name` VARCHAR(80) PRIMARY KEY,
    `dataset_code` VARCHAR(16) NOT NULL,
    `source_field` TEXT NOT NULL,
    `meaning` TEXT NOT NULL,
    `metric_unit` VARCHAR(40),
    `preferred_direction` ENUM('higher','lower','binary','none') NOT NULL,
    `invalid_sentinel` DOUBLE,
    `documented_threshold` DOUBLE,
    `positives_only` BOOLEAN NOT NULL,
    `evaluation_method` TEXT NOT NULL,
    FOREIGN KEY (dataset_code) REFERENCES dataset_sources(dataset_code),
    CHECK (positives_only IN (0,1))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `simulation_protocols` (
    `protocol_id` VARCHAR(80) PRIMARY KEY,
    `metric_name` VARCHAR(80) NOT NULL,
    `protocol_role` ENUM('paper','code_main','code_baseline') NOT NULL,
    `source_reference` TEXT NOT NULL,
    `object_mass_kg` DOUBLE NOT NULL,
    `mass_status` ENUM('confirmed','unconfirmed') NOT NULL,
    `translation_threshold_m` DOUBLE NOT NULL,
    `rotation_threshold_deg` DOUBLE NOT NULL,
    `hold_seconds` DOUBLE NOT NULL,
    `protocol_parameters` JSON NOT NULL,
    FOREIGN KEY (metric_name) REFERENCES metric_definitions(metric_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `validity_checks` (
    `check_code` VARCHAR(80) PRIMARY KEY,
    `dataset_scope` VARCHAR(16) NOT NULL,
    `check_origin` VARCHAR(16) NOT NULL,
    `scene_specific` BOOLEAN NOT NULL,
    `description` TEXT NOT NULL,
    CHECK (scene_specific IN (0,1))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `ingest_runs` (
    `ingest_run_id` CHAR(36) PRIMARY KEY,
    `script_name` VARCHAR(255) NOT NULL,
    `script_version` VARCHAR(128) NOT NULL,
    `started_at_utc` DATETIME(6) NOT NULL,
    `finished_at_utc` DATETIME(6),
    `mysql_version` VARCHAR(128) NOT NULL,
    `rows_parsed` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `rows_loaded` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `rows_rejected` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `validation_summary` JSON
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `asset_files` (
    `asset_id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `dataset_code` VARCHAR(16) NOT NULL,
    `source_file_relpath` VARCHAR(512) NOT NULL,
    `asset_kind` ENUM('archive','hdf5','npz','npy','mesh','sdf','urdf','mjcf','rgb','depth','pointcloud','camera_metadata','config','readme') NOT NULL,
    `original_location` TEXT NOT NULL,
    `storage_relpath` VARCHAR(512),
    `sha256` CHAR(64),
    `bytes` BIGINT UNSIGNED,
    `access_status` ENUM('available','not_downloaded','missing','restricted') NOT NULL,
    `ingest_run_id` CHAR(36) NOT NULL,
    UNIQUE (dataset_code,source_file_relpath),
    FOREIGN KEY (dataset_code) REFERENCES dataset_sources(dataset_code),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `ingest_run_files` (
    `ingest_run_id` CHAR(36) NOT NULL,
    `asset_id` BIGINT UNSIGNED NOT NULL,
    `source_file_sha256` CHAR(64) NOT NULL,
    `source_file_bytes` BIGINT UNSIGNED NOT NULL,
    `rows_parsed` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `rows_loaded` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `rows_rejected` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `validation_summary` JSON,
    PRIMARY KEY (ingest_run_id,asset_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    FOREIGN KEY (asset_id) REFERENCES asset_files(asset_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `objects` (
    `object_id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `dataset_code` VARCHAR(16) NOT NULL,
    `source_object_id` VARCHAR(255) NOT NULL,
    `category` VARCHAR(255),
    `mesh_asset_id` BIGINT UNSIGNED,
    `object_scale` DOUBLE,
    `object_frame` VARCHAR(64),
    `ingest_run_id` CHAR(36) NOT NULL,
    UNIQUE (dataset_code,source_object_id),
    FOREIGN KEY (dataset_code) REFERENCES dataset_sources(dataset_code),
    FOREIGN KEY (mesh_asset_id) REFERENCES asset_files(asset_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `split_assignments` (
    `object_id` BIGINT UNSIGNED PRIMARY KEY,
    `split` ENUM('train','val','test') NOT NULL,
    `split_origin` VARCHAR(40) NOT NULL,
    `source_official_split` ENUM('train','test'),
    `ingest_run_id` CHAR(36) NOT NULL,
    FOREIGN KEY (object_id) REFERENCES objects(object_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    CHECK (split_origin = 'primary_object_split_v1')
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `object_physical_properties` (
    `object_id` BIGINT UNSIGNED NOT NULL,
    `source_variant_id` VARCHAR(255) NOT NULL,
    `property_name` ENUM('mass','density','friction','scale','volume','center_of_mass','inertia') NOT NULL,
    `value` DOUBLE,
    `value_json` JSON,
    `unit` VARCHAR(32),
    `unit_status` ENUM('source_documented','not_stated_in_source') NOT NULL,
    `value_state` ENUM('present','not_provided_by_source','set_by_protocol','unavailable','unknown') NOT NULL,
    `source_field` VARCHAR(512),
    `source_asset_id` BIGINT UNSIGNED,
    `ingest_run_id` CHAR(36) NOT NULL,
    PRIMARY KEY (object_id,source_variant_id,property_name),
    FOREIGN KEY (object_id) REFERENCES objects(object_id),
    FOREIGN KEY (source_asset_id) REFERENCES asset_files(asset_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    CHECK (value_state = 'present' OR (`value` IS NULL AND value_json IS NULL)),
    CHECK (unit_status <> 'not_stated_in_source' OR unit IS NULL)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `scenes` (
    `scene_id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `dataset_code` VARCHAR(16) NOT NULL,
    `source_scene_id` VARCHAR(255) NOT NULL,
    `scene_kind` ENUM('dexnet21_pile') NOT NULL,
    `ingest_run_id` CHAR(36) NOT NULL,
    UNIQUE (dataset_code,source_scene_id),
    FOREIGN KEY (dataset_code) REFERENCES dataset_sources(dataset_code),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `scene_objects` (
    `scene_id` BIGINT UNSIGNED NOT NULL,
    `object_id` BIGINT UNSIGNED NOT NULL,
    `membership_basis` ENUM('grasped_in_datapoint') NOT NULL,
    `ingest_run_id` CHAR(36) NOT NULL,
    PRIMARY KEY (scene_id,object_id),
    FOREIGN KEY (scene_id) REFERENCES scenes(scene_id),
    FOREIGN KEY (object_id) REFERENCES objects(object_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `observations` (
    `observation_id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `scene_id` BIGINT UNSIGNED NOT NULL,
    `source_observation_ref` VARCHAR(255) NOT NULL,
    `subset` VARCHAR(100) NOT NULL,
    `tensor_file_number` CHAR(5) NOT NULL,
    `tensor_row_index` INT UNSIGNED NOT NULL,
    `traj_id` VARCHAR(100),
    `depth_asset_id` BIGINT UNSIGNED,
    `ingest_run_id` CHAR(36) NOT NULL,
    UNIQUE (source_observation_ref),
    UNIQUE (subset,tensor_file_number,tensor_row_index),
    FOREIGN KEY (scene_id) REFERENCES scenes(scene_id),
    FOREIGN KEY (depth_asset_id) REFERENCES asset_files(asset_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `grasps` (
    `grasp_id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `object_id` BIGINT UNSIGNED NOT NULL,
    `source_grasp_id` VARCHAR(255) NOT NULL,
    `gripper_id` VARCHAR(40) NOT NULL,
    `source_variant_id` VARCHAR(255) NOT NULL,
    `source_row_index` INT UNSIGNED NOT NULL,
    `pose_representation` ENUM('6dof_se3','planar_image','floating_hand_qpos') NOT NULL,
    `pose_from_frame` VARCHAR(64) NOT NULL,
    `pose_to_frame` VARCHAR(64) NOT NULL,
    `translation_unit` VARCHAR(32) NOT NULL,
    `pose_matrix_json` JSON,
    `source_asset_id` BIGINT UNSIGNED NOT NULL,
    `scene_cfg_asset_id` BIGINT UNSIGNED,
    `observation_id` BIGINT UNSIGNED,
    `ingest_run_id` CHAR(36) NOT NULL,
    UNIQUE (object_id,source_grasp_id),
    UNIQUE (source_asset_id,source_row_index),
    INDEX idx_grasp_hand_variant (gripper_id,source_variant_id),
    FOREIGN KEY (object_id) REFERENCES objects(object_id),
    FOREIGN KEY (gripper_id) REFERENCES grippers(gripper_id),
    FOREIGN KEY (source_asset_id) REFERENCES asset_files(asset_id),
    FOREIGN KEY (scene_cfg_asset_id) REFERENCES asset_files(asset_id),
    FOREIGN KEY (observation_id) REFERENCES observations(observation_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    CHECK (pose_representation <> 'floating_hand_qpos' OR (pose_matrix_json IS NULL AND observation_id IS NULL AND scene_cfg_asset_id IS NOT NULL AND pose_from_frame='hand_root' AND pose_to_frame='object' AND translation_unit='m'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `grasp_configurations` (
    `grasp_id` BIGINT UNSIGNED NOT NULL,
    `stage` ENUM('pregrasp','grasp','squeeze') NOT NULL,
    `root_tx` DOUBLE NOT NULL,
    `root_ty` DOUBLE NOT NULL,
    `root_tz` DOUBLE NOT NULL,
    `root_qw` DOUBLE NOT NULL,
    `root_qx` DOUBLE NOT NULL,
    `root_qy` DOUBLE NOT NULL,
    `root_qz` DOUBLE NOT NULL,
    `joint_values` JSON NOT NULL,
    `ingest_run_id` CHAR(36) NOT NULL,
    PRIMARY KEY (grasp_id,stage),
    FOREIGN KEY (grasp_id) REFERENCES grasps(grasp_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    CHECK (JSON_TYPE(joint_values) = 'ARRAY' AND JSON_LENGTH(joint_values) IN (16,22))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `grasp_metrics` (
    `grasp_id` BIGINT UNSIGNED NOT NULL,
    `metric_name` VARCHAR(80) NOT NULL,
    `metric_value` DOUBLE,
    `value_state` ENUM('present','invalid_sentinel','not_applicable','unknown','unavailable') NOT NULL,
    `ingest_run_id` CHAR(36) NOT NULL,
    PRIMARY KEY (grasp_id,metric_name),
    INDEX idx_metric_name (metric_name,metric_value),
    FOREIGN KEY (grasp_id) REFERENCES grasps(grasp_id),
    FOREIGN KEY (metric_name) REFERENCES metric_definitions(metric_name),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    CHECK (metric_name <> 'bodex_sim_pass_6dir' OR (metric_value IS NOT NULL AND metric_value = 1 AND value_state='present'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS `grasp_validity_flags` (
    `flag_id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `grasp_id` BIGINT UNSIGNED NOT NULL,
    `check_code` VARCHAR(80) NOT NULL,
    `scene_id` BIGINT UNSIGNED,
    `scene_key` BIGINT UNSIGNED GENERATED ALWAYS AS (IFNULL(scene_id,0)) STORED,
    `source_value` TEXT,
    `passed` BOOLEAN NOT NULL,
    `ingest_run_id` CHAR(36) NOT NULL,
    UNIQUE (grasp_id,check_code,scene_key),
    INDEX idx_check_pass (check_code,passed),
    FOREIGN KEY (grasp_id) REFERENCES grasps(grasp_id),
    FOREIGN KEY (check_code) REFERENCES validity_checks(check_code),
    FOREIGN KEY (scene_id) REFERENCES scenes(scene_id),
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(ingest_run_id),
    CHECK (passed IN (0,1))
) ENGINE=InnoDB;

