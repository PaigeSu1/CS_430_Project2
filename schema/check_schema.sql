USE cs430_team3;
SELECT VERSION() AS mysql_version;
SELECT COUNT(*) AS logical_tables FROM information_schema.tables
WHERE table_schema = 'cs430_team3' AND table_type = 'BASE TABLE';
SELECT 'dataset_sources' AS table_name, COUNT(*) AS n FROM dataset_sources
UNION ALL SELECT 'grippers', COUNT(*) FROM grippers
UNION ALL SELECT 'hand_models', COUNT(*) FROM hand_models
UNION ALL SELECT 'hand_joints', COUNT(*) FROM hand_joints
UNION ALL SELECT 'metric_definitions', COUNT(*) FROM metric_definitions
UNION ALL SELECT 'simulation_protocols', COUNT(*) FROM simulation_protocols
UNION ALL SELECT 'validity_checks', COUNT(*) FROM validity_checks;
SELECT hm.gripper_id, hm.n_joints AS expected_joints, COUNT(hj.joint_index) AS actual_joints,
 SUM(hj.mjcf_lower_rad IS NULL OR hj.mjcf_upper_rad IS NULL) AS missing_evaluation_limits,
 SUM(hj.synthesis_joint_name IS NULL OR hj.synthesis_lower_rad IS NULL OR hj.synthesis_upper_rad IS NULL) AS missing_synthesis_definitions
FROM hand_models hm LEFT JOIN hand_joints hj USING(gripper_id)
GROUP BY hm.gripper_id,hm.n_joints ORDER BY hm.gripper_id;
SELECT 'objects' AS table_name, COUNT(*) AS n FROM objects
UNION ALL SELECT 'grasps', COUNT(*) FROM grasps
UNION ALL SELECT 'grasp_configurations', COUNT(*) FROM grasp_configurations
UNION ALL SELECT 'grasp_metrics', COUNT(*) FROM grasp_metrics
UNION ALL SELECT 'grasp_validity_flags', COUNT(*) FROM grasp_validity_flags;
