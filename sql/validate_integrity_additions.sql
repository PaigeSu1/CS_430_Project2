-- Team 3 BODex read-only validation additions for Working-majority-v1
-- Run after USE cs430_team3; current schema has 20 logical tables.
-- All COUNT results below should be zero. Do not DELETE or UPDATE any rows.
USE cs430_team3;

-- 1. Locate missing parent records for required relationships.
-- INNER schema Foreign Keys should already prevent these, but provide independent evidence.
SELECT 'grasps.object_id -> objects' AS relationship_name, COUNT(*) AS orphan_count
FROM grasps g LEFT JOIN objects o ON o.object_id = g.object_id WHERE o.object_id IS NULL
UNION ALL SELECT 'grasps.gripper_id -> grippers', COUNT(*)
FROM grasps g LEFT JOIN grippers p ON p.gripper_id = g.gripper_id WHERE p.gripper_id IS NULL
UNION ALL SELECT 'grasps.source_asset_id -> asset_files', COUNT(*)
FROM grasps g LEFT JOIN asset_files a ON a.asset_id = g.source_asset_id WHERE a.asset_id IS NULL
UNION ALL SELECT 'grasps.scene_cfg_asset_id -> asset_files', COUNT(*)
FROM grasps g LEFT JOIN asset_files a ON a.asset_id = g.scene_cfg_asset_id WHERE a.asset_id IS NULL
UNION ALL SELECT 'grasps.ingest_run_id -> ingest_runs', COUNT(*)
FROM grasps g LEFT JOIN ingest_runs r ON r.ingest_run_id = g.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'grasp_configurations.grasp_id -> grasps', COUNT(*)
FROM grasp_configurations c LEFT JOIN grasps g ON g.grasp_id = c.grasp_id WHERE g.grasp_id IS NULL
UNION ALL SELECT 'grasp_configurations.ingest_run_id -> ingest_runs', COUNT(*)
FROM grasp_configurations c LEFT JOIN ingest_runs r ON r.ingest_run_id = c.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'grasp_metrics.grasp_id -> grasps', COUNT(*)
FROM grasp_metrics m LEFT JOIN grasps g ON g.grasp_id = m.grasp_id WHERE g.grasp_id IS NULL
UNION ALL SELECT 'grasp_metrics.metric_name -> metric_definitions', COUNT(*)
FROM grasp_metrics m LEFT JOIN metric_definitions d ON d.metric_name = m.metric_name WHERE d.metric_name IS NULL
UNION ALL SELECT 'grasp_metrics.ingest_run_id -> ingest_runs', COUNT(*)
FROM grasp_metrics m LEFT JOIN ingest_runs r ON r.ingest_run_id = m.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'grasp_validity_flags.grasp_id -> grasps', COUNT(*)
FROM grasp_validity_flags f LEFT JOIN grasps g ON g.grasp_id = f.grasp_id WHERE g.grasp_id IS NULL
UNION ALL SELECT 'grasp_validity_flags.check_code -> validity_checks', COUNT(*)
FROM grasp_validity_flags f LEFT JOIN validity_checks c ON c.check_code = f.check_code WHERE c.check_code IS NULL
UNION ALL SELECT 'grasp_validity_flags.ingest_run_id -> ingest_runs', COUNT(*)
FROM grasp_validity_flags f LEFT JOIN ingest_runs r ON r.ingest_run_id = f.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'split_assignments.object_id -> objects', COUNT(*)
FROM split_assignments s LEFT JOIN objects o ON o.object_id = s.object_id WHERE o.object_id IS NULL
UNION ALL SELECT 'split_assignments.ingest_run_id -> ingest_runs', COUNT(*)
FROM split_assignments s LEFT JOIN ingest_runs r ON r.ingest_run_id = s.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'object_physical_properties.object_id -> objects', COUNT(*)
FROM object_physical_properties p LEFT JOIN objects o ON o.object_id = p.object_id WHERE o.object_id IS NULL
UNION ALL SELECT 'object_physical_properties.source_asset_id -> asset_files', COUNT(*)
FROM object_physical_properties p LEFT JOIN asset_files a ON a.asset_id = p.source_asset_id WHERE p.source_asset_id IS NOT NULL AND a.asset_id IS NULL
UNION ALL SELECT 'object_physical_properties.ingest_run_id -> ingest_runs', COUNT(*)
FROM object_physical_properties p LEFT JOIN ingest_runs r ON r.ingest_run_id = p.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'asset_files.ingest_run_id -> ingest_runs', COUNT(*)
FROM asset_files a LEFT JOIN ingest_runs r ON r.ingest_run_id = a.ingest_run_id WHERE r.ingest_run_id IS NULL
UNION ALL SELECT 'ingest_run_files.asset_id -> asset_files', COUNT(*)
FROM ingest_run_files f LEFT JOIN asset_files a ON a.asset_id = f.asset_id WHERE a.asset_id IS NULL
UNION ALL SELECT 'ingest_run_files.ingest_run_id -> ingest_runs', COUNT(*)
FROM ingest_run_files f LEFT JOIN ingest_runs r ON r.ingest_run_id = f.ingest_run_id WHERE r.ingest_run_id IS NULL;

-- 2. Duplicate groups based on real schema natural keys.
-- Existing sql/validate_database.sql handles objects, grasps and source rows. These are the remaining key groups.
SELECT 'configurations (grasp_id,stage)' AS natural_key, COUNT(*) AS duplicate_groups
FROM (SELECT grasp_id,stage FROM grasp_configurations GROUP BY grasp_id,stage HAVING COUNT(*) > 1) d
UNION ALL SELECT 'metrics (grasp_id,metric_name)', COUNT(*)
FROM (SELECT grasp_id,metric_name FROM grasp_metrics GROUP BY grasp_id,metric_name HAVING COUNT(*) > 1) d
UNION ALL SELECT 'validity (grasp_id,check_code,scene_key)', COUNT(*)
FROM (SELECT grasp_id,check_code,scene_key FROM grasp_validity_flags GROUP BY grasp_id,check_code,scene_key HAVING COUNT(*) > 1) d
UNION ALL SELECT 'splits (object_id)', COUNT(*)
FROM (SELECT object_id FROM split_assignments GROUP BY object_id HAVING COUNT(*) > 1) d
UNION ALL SELECT 'properties (object_id,source_variant_id,property_name)', COUNT(*)
FROM (SELECT object_id,source_variant_id,property_name FROM object_physical_properties GROUP BY object_id,source_variant_id,property_name HAVING COUNT(*) > 1) d
UNION ALL SELECT 'assets (dataset_code,source_file_relpath)', COUNT(*)
FROM (SELECT dataset_code,source_file_relpath FROM asset_files GROUP BY dataset_code,source_file_relpath HAVING COUNT(*) > 1) d
UNION ALL SELECT 'ingest file pairs (ingest_run_id,asset_id)', COUNT(*)
FROM (SELECT ingest_run_id,asset_id FROM ingest_run_files GROUP BY ingest_run_id,asset_id HAVING COUNT(*) > 1) d;

-- 3. Catch extra stage rows as well as missing or duplicate stage names.
SELECT COUNT(*) AS wrong_configuration_stage_sets
FROM (
    SELECT g.grasp_id
    FROM grasps g LEFT JOIN grasp_configurations c ON c.grasp_id = g.grasp_id
    GROUP BY g.grasp_id
    HAVING COUNT(c.grasp_id) <> 3
       OR COUNT(DISTINCT c.stage) <> 3
       OR COUNT(DISTINCT CASE WHEN c.stage IN ('pregrasp','grasp','squeeze') THEN c.stage END) <> 3
) s;

-- 4. Every grasp should inherit an object with its instructor-assigned split.
SELECT COUNT(*) AS grasps_without_object_split
FROM grasps g
JOIN objects o ON o.object_id = g.object_id
LEFT JOIN split_assignments s ON s.object_id = o.object_id
WHERE s.object_id IS NULL;

-- 5. Optional foreign-key metadata: should show the declared relationships in current DB.
SELECT table_name, column_name, referenced_table_name, referenced_column_name
FROM information_schema.key_column_usage
WHERE table_schema = DATABASE() AND referenced_table_name IS NOT NULL
ORDER BY table_name, column_name;
