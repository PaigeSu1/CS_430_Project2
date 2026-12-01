USE cs430_team3;

-- QUERY H: Required research exports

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

