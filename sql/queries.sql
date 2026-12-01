-- requried research queries A-P and views 

USE cs430_team3;

-- ==========================================
-- QUERY A: Dataset object and grasp counts
-- ==========================================

SELECT
    d.dataset_code,
    COUNT(DISTINCT o.object_id) AS total_objects,
    COUNT(DISTINCT g.grasp_id) AS total_grasps
FROM dataset_sources d
LEFT JOIN objects o
    ON d.dataset_code = o.dataset_code
LEFT JOIN grasps g
    ON o.object_id = g.object_id
GROUP BY d.dataset_code;


-- ==========================================
-- QUERY B: Dataset, object, gripper and grasp
-- ==========================================

SELECT
    d.dataset_code,
    d.source_version,
    o.source_object_id,
    o.category,
    h.gripper_name,
    g.source_grasp_id
FROM grasps g
JOIN objects o
    ON g.object_id = o.object_id
JOIN dataset_sources d
    ON o.dataset_code = d.dataset_code
JOIN grippers h
    ON g.gripper_id = h.gripper_id
LIMIT 100;


-- ==========================================
-- QUERY C: Original object and configurations
-- ==========================================

SELECT
    o.source_object_id,
    g.source_grasp_id,
    g.gripper_id,
    a.source_file_relpath AS mesh_path,
    c.stage,
    c.root_tx,
    c.root_ty,
    c.root_tz,
    c.root_qw,
    c.root_qx,
    c.root_qy,
    c.root_qz,
    c.joint_values
FROM objects o
JOIN grasps g
    ON o.object_id = g.object_id
JOIN grasp_configurations c
    ON g.grasp_id = c.grasp_id
JOIN asset_files a
    ON o.mesh_asset_id = a.asset_id
WHERE o.source_object_id =
    'core_bottle_1ffd7113492d375593202bf99dddc268'
ORDER BY g.grasp_id, c.stage;


-- ==========================================
-- QUERY D: Source metric aggregation
-- ==========================================

SELECT
    m.metric_name,
    COUNT(*) AS metric_records,
    MIN(m.metric_value) AS minimum_value,
    MAX(m.metric_value) AS maximum_value,
    AVG(m.metric_value) AS average_value
FROM grasp_metrics m
WHERE m.value_state = 'present'
GROUP BY m.metric_name;

-- BODex is positives-only.
-- The average is not an overall success rate.


-- ==========================================
-- QUERY E: Missing information
-- ==========================================

SELECT
    property_name,
    value_state,
    unit_status,
    COUNT(*) AS total
FROM object_physical_properties
GROUP BY property_name, value_state, unit_status;

SELECT
    grasp_id,
    source_grasp_id
FROM grasps
WHERE pose_from_frame IS NULL
   OR pose_to_frame IS NULL
   OR translation_unit IS NULL
   OR pose_from_frame = ''
   OR pose_to_frame = ''
   OR translation_unit = '';


-- ==========================================
-- QUERY F: Database integrity
-- ==========================================

-- Duplicate source grasp identifiers
SELECT
    object_id,
    source_grasp_id,
    COUNT(*) AS duplicate_count
FROM grasps
GROUP BY object_id, source_grasp_id
HAVING COUNT(*) > 1;

-- Invalid ingest references
SELECT g.grasp_id
FROM grasps g
LEFT JOIN ingest_runs r
    ON g.ingest_run_id = r.ingest_run_id
WHERE r.ingest_run_id IS NULL;

-- Missing configuration stages
SELECT
    g.grasp_id,
    COUNT(c.stage) AS stage_count
FROM grasps g
LEFT JOIN grasp_configurations c
    ON g.grasp_id = c.grasp_id
GROUP BY g.grasp_id
HAVING COUNT(c.stage) <> 3;


-- ==========================================
-- QUERY G: Validity outcomes
-- ==========================================

SELECT
    check_code,
    passed,
    COUNT(*) AS total
FROM grasp_validity_flags
GROUP BY check_code, passed
ORDER BY check_code, passed;


-- ==========================================
-- QUERY H: Required research exports
-- ==========================================

-- The six export SELECT statements are implemented
-- in etl/export_data.py under EXPORT_QUERIES.
-- Execute that program after the full import.

-- QUERY H: Required research exports from the generated file 

-- ==================================
-- Export 1: export_manifest.csv
-- ==================================

SELECT
            d.dataset_code AS source_name,
            d.source_version,
            o.source_object_id,
            g.source_grasp_id,
            g.gripper_id,
            mesh.source_file_relpath AS mesh_relpath,
            'grasp_configurations_export.csv'
                AS grasp_pose_relpath_or_json,
            g.pose_representation,
            g.pose_from_frame,
            g.pose_to_frame,
            g.translation_unit,
            m.metric_name,
            m.metric_value,
            md.metric_unit,
            md.preferred_direction AS metric_direction,
            CASE
                WHEN m.value_state = 'invalid_sentinel'
                THEN 'true'
                ELSE 'false'
            END AS metric_invalid_flag,
            m.value_state AS metric_value_state,
            a.source_file_relpath,
            a.sha256 AS source_file_sha256,
            NULL AS source_scene_id,
            NULL AS source_observation_ref,
            s.split,
            s.split_origin,
            s.source_official_split,
            m.ingest_run_id
        FROM grasps g
        JOIN objects o
            ON g.object_id = o.object_id
        JOIN dataset_sources d
            ON o.dataset_code = d.dataset_code
        JOIN grasp_metrics m
            ON g.grasp_id = m.grasp_id
        JOIN metric_definitions md
            ON m.metric_name = md.metric_name
        JOIN asset_files a
            ON g.source_asset_id = a.asset_id
        LEFT JOIN asset_files mesh
            ON o.mesh_asset_id = mesh.asset_id
        JOIN split_assignments s
            ON o.object_id = s.object_id
        WHERE o.dataset_code = 'bodex';

-- ==================================
-- Export 2: object_properties_export.csv
-- ==================================

SELECT
            d.dataset_code AS source_name,
            d.source_version,
            o.source_object_id,
            p.source_variant_id,
            p.property_name,
            p.value,
            p.value_json,
            p.unit,
            p.unit_status,
            p.value_state,
            p.source_field,
            a.source_file_relpath,
            a.sha256 AS source_file_sha256,
            p.ingest_run_id
        FROM object_physical_properties p
        JOIN objects o
            ON p.object_id = o.object_id
        JOIN dataset_sources d
            ON o.dataset_code = d.dataset_code
        LEFT JOIN asset_files a
            ON p.source_asset_id = a.asset_id
        WHERE o.dataset_code = 'bodex';

-- ==================================
-- Export 3: scene_links_export.csv
-- ==================================

SELECT
            d.dataset_code AS source_name,
            d.source_version,
            s.source_scene_id,
            s.scene_kind,
            NULL AS source_official_split,
            o.source_object_id,
            NULL AS source_object_index,
            so.membership_basis,
            so.ingest_run_id
        FROM scene_objects so
        JOIN scenes s
            ON so.scene_id = s.scene_id
        JOIN objects o
            ON so.object_id = o.object_id
        JOIN dataset_sources d
            ON s.dataset_code = d.dataset_code
        WHERE d.dataset_code = 'bodex';

-- ==================================
-- Export 4: grasp_validity_export.csv
-- ==================================

SELECT
            d.dataset_code AS source_name,
            d.source_version,
            o.source_object_id,
            g.source_grasp_id,
            v.check_code,
            vc.check_origin,
            s.source_scene_id,
            v.source_value,
            CASE
                WHEN v.passed = 1 THEN 'true'
                ELSE 'false'
            END AS passed,
            v.ingest_run_id
        FROM grasp_validity_flags v
        JOIN grasps g
            ON v.grasp_id = g.grasp_id
        JOIN objects o
            ON g.object_id = o.object_id
        JOIN dataset_sources d
            ON o.dataset_code = d.dataset_code
        JOIN validity_checks vc
            ON v.check_code = vc.check_code
        LEFT JOIN scenes s
            ON v.scene_id = s.scene_id
        WHERE o.dataset_code = 'bodex';

-- ==================================
-- Export 5: ingest_runs_export.csv
-- ==================================

SELECT
            r.ingest_run_id,
            r.script_name,
            r.script_version,
            r.started_at_utc,
            r.finished_at_utc,
            r.mysql_version,
            a.source_file_relpath,
            f.source_file_sha256,
            f.source_file_bytes,
            f.rows_parsed,
            f.rows_loaded,
            f.rows_rejected,
            f.validation_summary
        FROM ingest_runs r
        JOIN ingest_run_files f
            ON r.ingest_run_id = f.ingest_run_id
        JOIN asset_files a
            ON f.asset_id = a.asset_id
        WHERE a.dataset_code = 'bodex';

-- ==================================
-- Export 6: grasp_configurations_export.csv
-- ==================================

SELECT
            d.dataset_code AS source_name,
            d.source_version,
            o.source_object_id,
            g.source_grasp_id,
            g.gripper_id,
            c.stage,
            c.root_tx,
            c.root_ty,
            c.root_tz,
            c.root_qw,
            c.root_qx,
            c.root_qy,
            c.root_qz,
            c.joint_values AS joint_values_json,
            a.source_file_relpath,
            c.ingest_run_id
        FROM grasp_configurations c
        JOIN grasps g
            ON c.grasp_id = g.grasp_id
        JOIN objects o
            ON g.object_id = o.object_id
        JOIN dataset_sources d
            ON o.dataset_code = d.dataset_code
        JOIN asset_files a
            ON g.source_asset_id = a.asset_id
        WHERE o.dataset_code = 'bodex';




-- ==========================================
-- QUERY I: Grasps by robotic hand
-- ==========================================

SELECT
    h.gripper_name,
    COUNT(*) AS total_grasps
FROM grasps g
JOIN grippers h
    ON g.gripper_id = h.gripper_id
GROUP BY h.gripper_name
ORDER BY total_grasps DESC;


-- ==========================================
-- QUERY J: Grasps by scale
-- ==========================================

SELECT
    p.value AS object_scale,
    COUNT(*) AS total_grasps
FROM grasps g
JOIN object_physical_properties p
    ON g.object_id = p.object_id
   AND g.source_variant_id = p.source_variant_id
WHERE p.property_name = 'scale'
GROUP BY p.value
ORDER BY p.value;


-- ==========================================
-- QUERY K: Primary split distribution
-- ==========================================

SELECT
    s.split,
    COUNT(DISTINCT s.object_id) AS total_objects,
    COUNT(g.grasp_id) AS total_grasps
FROM split_assignments s
LEFT JOIN grasps g
    ON s.object_id = g.object_id
GROUP BY s.split;


-- ==========================================
-- QUERY L: Objects with the most grasps
-- ==========================================

SELECT
    o.source_object_id,
    o.category,
    COUNT(*) AS total_grasps
FROM objects o
JOIN grasps g
    ON o.object_id = g.object_id
GROUP BY o.object_id, o.source_object_id, o.category
ORDER BY total_grasps DESC
LIMIT 20;


-- ==========================================
-- QUERY M: LEAP joint-limit violations
-- ==========================================

SELECT
    o.source_object_id,
    g.source_variant_id,
    COUNT(*) AS failed_joint_checks
FROM grasp_validity_flags v
JOIN grasps g
    ON v.grasp_id = g.grasp_id
JOIN objects o
    ON g.object_id = o.object_id
WHERE g.gripper_id = 'bodex_leap_right'
  AND v.check_code =
      'bodex_joints_within_mjcf_limits'
  AND v.passed = 0
GROUP BY o.source_object_id, g.source_variant_id
ORDER BY failed_joint_checks DESC;


-- ==========================================
-- QUERY N: Hand and scale combinations
-- ==========================================

SELECT
    g.gripper_id,
    p.value AS object_scale,
    COUNT(*) AS total_grasps
FROM grasps g
JOIN object_physical_properties p
    ON g.object_id = p.object_id
   AND g.source_variant_id = p.source_variant_id
WHERE p.property_name = 'scale'
GROUP BY g.gripper_id, p.value
ORDER BY g.gripper_id, p.value;


-- ==========================================
-- QUERY O: Primary vs official splits
-- ==========================================

SELECT
    split,
    source_official_split,
    COUNT(*) AS total_objects
FROM split_assignments
GROUP BY split, source_official_split;


-- ==========================================
-- QUERY P: Source file provenance
-- ==========================================

SELECT
    asset_kind,
    COUNT(*) AS total_files,
    COUNT(sha256) AS files_with_checksums,
    SUM(bytes) AS total_bytes
FROM asset_files
GROUP BY asset_kind;


-- ==========================================
-- VIEW 1: Grasp research details
-- ==========================================

CREATE OR REPLACE VIEW v_grasp_details AS
SELECT
    g.grasp_id,
    o.dataset_code,
    o.source_object_id,
    o.category,
    g.source_grasp_id,
    g.gripper_id,
    g.source_variant_id,
    s.split,
    s.source_official_split,
    m.metric_name,
    m.metric_value
FROM grasps g
JOIN objects o
    ON g.object_id = o.object_id
JOIN split_assignments s
    ON o.object_id = s.object_id
JOIN grasp_metrics m
    ON g.grasp_id = m.grasp_id;


-- ==========================================
-- VIEW 2: Validity summary by robotic hand
-- ==========================================

CREATE OR REPLACE VIEW v_validity_summary AS
SELECT
    g.gripper_id,
    v.check_code,
    v.passed,
    COUNT(*) AS total_grasps
FROM grasp_validity_flags v
JOIN grasps g
    ON v.grasp_id = g.grasp_id
GROUP BY
    g.gripper_id,
    v.check_code,
    v.passed;

