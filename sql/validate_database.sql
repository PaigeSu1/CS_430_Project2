-- verfiy the imported database


USE cs430_team3;

-- ==================================================
-- CS 430 FINAL PROJECT - TEAM 3
-- BODex Database Validation
-- ==================================================


-- ==================================================
-- VALIDATION 1: Verify expected table counts
-- ==================================================

SELECT
    table_name,
    expected_count,
    actual_count,
    CASE
        WHEN expected_count = actual_count
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_result
FROM (

    SELECT
        'objects' AS table_name,
        796 AS expected_count,
        COUNT(*) AS actual_count
    FROM objects

    UNION ALL

    SELECT 'asset_files', 13532, COUNT(*)
    FROM asset_files

    UNION ALL

    SELECT 'split_assignments', 796, COUNT(*)
    FROM split_assignments

    UNION ALL

    SELECT 'object_physical_properties', 12736, COUNT(*)
    FROM object_physical_properties

    UNION ALL

    SELECT 'grasps', 1359944, COUNT(*)
    FROM grasps

    UNION ALL

    SELECT 'grasp_configurations', 4079832, COUNT(*)
    FROM grasp_configurations

    UNION ALL

    SELECT 'grasp_metrics', 1359944, COUNT(*)
    FROM grasp_metrics

    UNION ALL

    SELECT 'grasp_validity_flags', 6799720, COUNT(*)
    FROM grasp_validity_flags

    UNION ALL

    SELECT 'scenes', 0, COUNT(*)
    FROM scenes

    UNION ALL

    SELECT 'scene_objects', 0, COUNT(*)
    FROM scene_objects

    UNION ALL

    SELECT 'observations', 0, COUNT(*)
    FROM observations

) AS table_validation;


-- ==================================================
-- VALIDATION 2: Verify grasp counts by robotic hand
-- ==================================================

SELECT
    gripper_id,
    COUNT(*) AS actual_grasps,
    CASE gripper_id
        WHEN 'bodex_allegro_right' THEN 451800
        WHEN 'bodex_leap_right' THEN 454794
        WHEN 'bodex_shadow_right' THEN 453350
    END AS expected_grasps,
    CASE
        WHEN COUNT(*) =
            CASE gripper_id
                WHEN 'bodex_allegro_right' THEN 451800
                WHEN 'bodex_leap_right' THEN 454794
                WHEN 'bodex_shadow_right' THEN 453350
            END
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_result
FROM grasps
GROUP BY gripper_id;


-- ==================================================
-- VALIDATION 3: Check duplicate object identifiers
-- Expected: zero duplicate groups
-- ==================================================

SELECT COUNT(*) AS duplicate_object_groups
FROM (
    SELECT dataset_code, source_object_id
    FROM objects
    GROUP BY dataset_code, source_object_id
    HAVING COUNT(*) > 1
) AS duplicates;


-- ==================================================
-- VALIDATION 4: Check duplicate grasp identifiers
-- Expected: zero duplicate groups
-- ==================================================

SELECT COUNT(*) AS duplicate_grasp_groups
FROM (
    SELECT object_id, source_grasp_id
    FROM grasps
    GROUP BY object_id, source_grasp_id
    HAVING COUNT(*) > 1
) AS duplicates;


-- ==================================================
-- VALIDATION 5: Check duplicate source file rows
-- Expected: zero duplicate groups
-- ==================================================

SELECT COUNT(*) AS duplicate_source_rows
FROM (
    SELECT source_asset_id, source_row_index
    FROM grasps
    GROUP BY source_asset_id, source_row_index
    HAVING COUNT(*) > 1
) AS duplicates;


-- ==================================================
-- VALIDATION 6: Check configuration stages
-- Every grasp must contain exactly three stages.
-- Expected: zero incorrect grasps
-- ==================================================

SELECT COUNT(*) AS incorrect_stage_counts
FROM (
    SELECT g.grasp_id
    FROM grasps g
    LEFT JOIN grasp_configurations c
        ON g.grasp_id = c.grasp_id
    GROUP BY g.grasp_id
    HAVING COUNT(DISTINCT c.stage) <> 3
) AS incorrect_stages;


-- ==================================================
-- VALIDATION 7: Verify configuration stage totals
-- ==================================================

SELECT
    stage,
    COUNT(*) AS total_configurations
FROM grasp_configurations
GROUP BY stage;


-- ==================================================
-- VALIDATION 8: Verify joint dimensions
-- Shadow = 22 joints
-- Allegro and LEAP = 16 joints
-- Expected: zero incorrect configurations
-- ==================================================

SELECT COUNT(*) AS incorrect_joint_dimensions
FROM grasp_configurations c
JOIN grasps g
    ON c.grasp_id = g.grasp_id
WHERE
    JSON_LENGTH(c.joint_values) IS NULL
    OR
    (
        g.gripper_id = 'bodex_shadow_right'
        AND JSON_LENGTH(c.joint_values) <> 22
    )
    OR
    (
        g.gripper_id IN (
            'bodex_allegro_right',
            'bodex_leap_right'
        )
        AND JSON_LENGTH(c.joint_values) <> 16
    );


-- ==================================================
-- VALIDATION 9: Verify one metric per grasp
-- Expected: zero incorrect metric counts
-- ==================================================

SELECT COUNT(*) AS incorrect_metric_counts
FROM (
    SELECT g.grasp_id
    FROM grasps g
    LEFT JOIN grasp_metrics m
        ON g.grasp_id = m.grasp_id
    GROUP BY g.grasp_id
    HAVING COUNT(m.metric_name) <> 1
) AS incorrect_metrics;


-- ==================================================
-- VALIDATION 10: Verify original BODex metric
-- Expected: zero incorrect metric values
-- ==================================================

SELECT COUNT(*) AS incorrect_metric_values
FROM grasp_metrics
WHERE metric_name <> 'bodex_sim_pass_6dir'
   OR metric_value IS NULL
   OR metric_value <> 1
   OR value_state <> 'present';


-- ==================================================
-- VALIDATION 11: Verify five flags per grasp
-- Expected: zero incorrect validity counts
-- ==================================================

SELECT COUNT(*) AS incorrect_validity_counts
FROM (
    SELECT g.grasp_id
    FROM grasps g
    LEFT JOIN grasp_validity_flags v
        ON g.grasp_id = v.grasp_id
    GROUP BY g.grasp_id
    HAVING COUNT(v.flag_id) <> 5
        OR COUNT(DISTINCT v.check_code) <> 5
) AS incorrect_flags;


-- ==================================================
-- VALIDATION 12: Summarize all validity checks
-- ==================================================

SELECT
    check_code,
    COUNT(*) AS total_checks,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END)
        AS passed_checks,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END)
        AS failed_checks
FROM grasp_validity_flags
GROUP BY check_code
ORDER BY check_code;


-- ==================================================
-- VALIDATION 13: Joint-limit failures by hand
-- ==================================================

SELECT
    g.gripper_id,
    COUNT(*) AS total_checks,
    SUM(CASE WHEN v.passed = 1 THEN 1 ELSE 0 END)
        AS passed_checks,
    SUM(CASE WHEN v.passed = 0 THEN 1 ELSE 0 END)
        AS failed_checks
FROM grasp_validity_flags v
JOIN grasps g
    ON v.grasp_id = g.grasp_id
WHERE v.check_code =
    'bodex_joints_within_mjcf_limits'
GROUP BY g.gripper_id;


-- ==================================================
-- VALIDATION 14: Total joint-limit failures
-- Expected from previous source validation: 3551
-- ==================================================

SELECT
    COUNT(*) AS total_joint_limit_failures
FROM grasp_validity_flags
WHERE check_code =
    'bodex_joints_within_mjcf_limits'
AND passed = 0;


-- ==================================================
-- VALIDATION 15: Failures by ingest run
-- Explains differences between sample and full import.
-- ==================================================

SELECT
    v.ingest_run_id,
    COUNT(*) AS joint_limit_failures
FROM grasp_validity_flags v
WHERE v.check_code =
    'bodex_joints_within_mjcf_limits'
AND v.passed = 0
GROUP BY v.ingest_run_id;


-- ==================================================
-- VALIDATION 16: Verify primary split assignments
-- ==================================================

SELECT
    split,
    COUNT(*) AS actual_objects,
    CASE split
        WHEN 'train' THEN 621
        WHEN 'val' THEN 95
        WHEN 'test' THEN 80
    END AS expected_objects
FROM split_assignments
GROUP BY split;


-- ==================================================
-- VALIDATION 17: Check objects without split records
-- Expected: zero
-- ==================================================

SELECT COUNT(*) AS objects_without_split
FROM objects o
LEFT JOIN split_assignments s
    ON o.object_id = s.object_id
WHERE s.object_id IS NULL;


-- ==================================================
-- VALIDATION 18: Compare official and primary splits
-- ==================================================

SELECT
    split AS primary_split,
    source_official_split,
    COUNT(*) AS total_objects
FROM split_assignments
GROUP BY split, source_official_split;


-- ==================================================
-- VALIDATION 19: Verify physical property states
-- ==================================================

SELECT
    property_name,
    value_state,
    COUNT(*) AS total_properties
FROM object_physical_properties
GROUP BY property_name, value_state;


-- ==================================================
-- VALIDATION 20: Check physical property consistency
-- Expected: zero
-- ==================================================

SELECT COUNT(*) AS incorrect_physical_properties
FROM object_physical_properties
WHERE
    (
        property_name = 'scale'
        AND (
            value_state <> 'present'
            OR value IS NULL
            OR value <= 0
        )
    )
    OR
    (
        property_name IN ('mass', 'density', 'friction')
        AND (
            value_state <> 'set_by_protocol'
            OR value IS NOT NULL
            OR value_json IS NOT NULL
        )
    );


-- ==================================================
-- VALIDATION 21: Verify pose representation
-- Expected: zero incorrect grasps
-- ==================================================

SELECT COUNT(*) AS incorrect_pose_records
FROM grasps
WHERE pose_representation IS NULL
   OR pose_representation <> 'floating_hand_qpos'
   OR pose_from_frame IS NULL
   OR pose_from_frame <> 'hand_root'
   OR pose_to_frame IS NULL
   OR pose_to_frame <> 'object'
   OR translation_unit IS NULL
   OR translation_unit <> 'm'
   OR scene_cfg_asset_id IS NULL;


-- ==================================================
-- VALIDATION 22: Verify source asset checksums
-- Expected: zero missing checksums
-- ==================================================

SELECT COUNT(*) AS missing_source_checksums
FROM asset_files
WHERE access_status = 'available'
AND (
    sha256 IS NULL
    OR CHAR_LENGTH(sha256) <> 64
);


-- ==================================================
-- VALIDATION 23: Verify grasp ingest references
-- Expected: zero invalid references
-- ==================================================

SELECT COUNT(*) AS invalid_ingest_references
FROM grasps g
LEFT JOIN ingest_runs r
    ON g.ingest_run_id = r.ingest_run_id
WHERE r.ingest_run_id IS NULL;


-- ==================================================
-- VALIDATION 24: Verify source file references
-- Expected: zero invalid references
-- ==================================================

SELECT COUNT(*) AS invalid_source_references
FROM grasps g
LEFT JOIN asset_files a
    ON g.source_asset_id = a.asset_id
WHERE a.asset_id IS NULL;


-- ==================================================
-- VALIDATION 25: Verify completed ingest runs
-- ==================================================

SELECT
    ingest_run_id,
    script_name,
    script_version,
    started_at_utc,
    finished_at_utc,
    rows_parsed,
    rows_loaded,
    rows_rejected,
    validation_summary
FROM ingest_runs
ORDER BY started_at_utc;


-- ==================================================
-- VALIDATION 26: Verify distinct grasp source files
-- Expected: 9552
-- ==================================================

SELECT
    COUNT(DISTINCT source_asset_id)
        AS imported_grasp_files
FROM grasps;


-- ==================================================
-- VALIDATION 27: Verify registered asset types
-- ==================================================

SELECT
    asset_kind,
    COUNT(*) AS total_assets,
    SUM(bytes) AS total_bytes
FROM asset_files
GROUP BY asset_kind;


-- ==================================================
-- VALIDATION 28: Verify evaluation joint limits
-- Expected: zero missing limits for each hand
-- ==================================================

SELECT
    gripper_id,
    COUNT(*) AS total_joints,
    SUM(
        CASE
            WHEN mjcf_lower_rad IS NULL
              OR mjcf_upper_rad IS NULL
            THEN 1
            ELSE 0
        END
    ) AS missing_limits
FROM hand_joints
GROUP BY gripper_id;
