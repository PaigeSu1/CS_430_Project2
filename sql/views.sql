
USE cs430_team3;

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
