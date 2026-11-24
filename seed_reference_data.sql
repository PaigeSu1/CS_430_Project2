-- Re-runnable seed: existing reference rows remain unchanged.
USE cs430_team3;
START TRANSACTION;
INSERT INTO dataset_sources (`dataset_code`, `source_version`, `source_url`, `license_note`, `retrieval_snapshot`) VALUES
('acronym', 'acronym.tar.gz', 'https://github.com/NVlabs/acronym', 'CC BY-NC 4.0 dataset; separate mesh terms; do not redistribute.', 'acronym.tar.gz'),
('dexnet21', 'dexnet_2.1.zip', 'https://berkeleyautomation.github.io/dex-net/', 'Licence unconfirmed; do not redistribute.', 'dexnet_2.1.zip'),
('bodex', 'bodex_hf_7f25e59b', 'https://huggingface.co/datasets/JiayiChenPKU/BODex', 'CC BY-NC 4.0; upstream mesh terms unconfirmed; do not redistribute.', '7f25e59b111ef3405aea242199ec3e07f2965c13')
ON DUPLICATE KEY UPDATE dataset_code = dataset_sources.dataset_code;

INSERT INTO grippers (`gripper_id`, `dataset_code`, `gripper_name`, `gripper_type`, `source_evidence`) VALUES
('franka_panda', 'acronym', 'Franka Panda', 'parallel_jaw', 'gripper/type = panda'),
('yumi_5cm', 'dexnet21', 'ABB YuMi 5 cm', 'parallel_jaw', 'README and config.yaml: yumi_metal_spline'),
('bodex_allegro_right', 'bodex', 'Allegro right hand', 'dexterous_hand', 'DexGraspBench d9ea6cf assets/hand/allegro/right_hand.xml'),
('bodex_leap_right', 'bodex', 'Leap right hand', 'dexterous_hand', 'DexGraspBench d9ea6cf assets/hand/leap/right_hand.xml'),
('bodex_shadow_right', 'bodex', 'Shadow right hand', 'dexterous_hand', 'DexGraspBench d9ea6cf assets/hand/shadow/right_hand.xml')
ON DUPLICATE KEY UPDATE gripper_id = grippers.gripper_id;

INSERT INTO hand_models (`gripper_id`, `n_joints`, `config_width`, `root_layout`, `translation_unit`, `angle_unit`, `quaternion_order`, `mjcf_model_file`, `mjcf_commit`, `synthesis_model_file`, `synthesis_revision`, `reference_note`) VALUES
('bodex_allegro_right', 16, 23, 'tx,ty,tz,qw,qx,qy,qz', 'm', 'rad', 'wxyz', 'assets/hand/allegro/right_hand.xml', 'd9ea6cf', 'src/curobo/content/assets/robot/allegro_description/allegro_hand_description_right.urdf', NULL, 'Evaluation limits verified for Allegro/Shadow; LEAP submodule pin and synthesis release provenance pending.'),
('bodex_leap_right', 16, 23, 'tx,ty,tz,qw,qx,qy,qz', 'm', 'rad', 'wxyz', 'assets/hand/leap/right_hand.xml', 'd9ea6cf', 'src/curobo/content/assets/robot/leap_description/urdf/leap_hand_simplified.urdf', NULL, 'Evaluation limits verified for Allegro/Shadow; LEAP submodule pin and synthesis release provenance pending.'),
('bodex_shadow_right', 22, 29, 'tx,ty,tz,qw,qx,qy,qz', 'm', 'rad', 'wxyz', 'assets/hand/shadow/right_hand.xml', 'd9ea6cf', NULL, NULL, 'Evaluation limits verified for Allegro/Shadow; LEAP submodule pin and synthesis release provenance pending.')
ON DUPLICATE KEY UPDATE gripper_id = hand_models.gripper_id;

INSERT INTO hand_joints (`gripper_id`, `joint_index`, `joint_name`, `mjcf_lower_rad`, `mjcf_upper_rad`, `synthesis_joint_name`, `synthesis_lower_rad`, `synthesis_upper_rad`, `reference_note`) VALUES
('bodex_allegro_right', 0, 'ffj0', -0.47, 0.47, 'joint_0.0', -0.47, 0.47, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 1, 'ffj1', -0.196, 1.61, 'joint_1.0', -0.196, 1.61, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 2, 'ffj2', -0.174, 1.709, 'joint_2.0', -0.174, 1.709, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 3, 'ffj3', -0.227, 1.618, 'joint_3.0', -0.227, 1.618, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 4, 'mfj0', -0.47, 0.47, 'joint_4.0', -0.47, 0.47, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 5, 'mfj1', -0.196, 1.61, 'joint_5.0', -0.196, 1.61, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 6, 'mfj2', -0.174, 1.709, 'joint_6.0', -0.174, 1.709, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 7, 'mfj3', -0.227, 1.618, 'joint_7.0', -0.227, 1.618, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 8, 'rfj0', -0.47, 0.47, 'joint_8.0', -0.47, 0.47, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 9, 'rfj1', -0.196, 1.61, 'joint_9.0', -0.196, 1.61, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 10, 'rfj2', -0.174, 1.709, 'joint_10.0', -0.174, 1.709, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 11, 'rfj3', -0.227, 1.618, 'joint_11.0', -0.227, 1.618, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 12, 'thj0', 0.263, 1.396, 'joint_12.0', 0.263, 1.396, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 13, 'thj1', -0.105, 1.163, 'joint_13.0', -0.105, 1.163, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 14, 'thj2', -0.189, 1.644, 'joint_14.0', -0.189, 1.644, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_allegro_right', 15, 'thj3', -0.162, 1.719, 'joint_15.0', -0.162, 1.719, 'MJCF d9ea6cf; synthesis public main URDF, release commit unconfirmed.'),
('bodex_shadow_right', 0, 'rh_FFJ4', -0.349066, 0.349066, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 1, 'rh_FFJ3', -0.261799, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 2, 'rh_FFJ2', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 3, 'rh_FFJ1', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 4, 'rh_MFJ4', -0.349066, 0.349066, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 5, 'rh_MFJ3', -0.261799, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 6, 'rh_MFJ2', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 7, 'rh_MFJ1', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 8, 'rh_RFJ4', -0.349066, 0.349066, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 9, 'rh_RFJ3', -0.261799, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 10, 'rh_RFJ2', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 11, 'rh_RFJ1', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 12, 'rh_LFJ5', 0, 0.785398, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 13, 'rh_LFJ4', -0.349066, 0.349066, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 14, 'rh_LFJ3', -0.261799, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 15, 'rh_LFJ2', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 16, 'rh_LFJ1', 0, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 17, 'rh_THJ5', -1.0472, 1.0472, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 18, 'rh_THJ4', 0, 1.22173, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 19, 'rh_THJ3', -0.20944, 0.20944, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 20, 'rh_THJ2', -0.698132, 0.698132, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_shadow_right', 21, 'rh_THJ1', -0.261799, 1.5708, NULL, NULL, NULL, 'MJCF d9ea6cf; synthesis model not verified.'),
('bodex_leap_right', 0, 'if_mcp', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 1, 'if_rot', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 2, 'if_pip', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 3, 'if_dip', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 4, 'mf_mcp', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 5, 'mf_rot', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 6, 'mf_pip', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 7, 'mf_dip', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 8, 'rf_mcp', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 9, 'rf_rot', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 10, 'rf_pip', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 11, 'rf_dip', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 12, 'th_cmc', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 13, 'th_axl', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 14, 'th_mcp', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.'),
('bodex_leap_right', 15, 'th_ipl', NULL, NULL, NULL, NULL, NULL, 'Joint order from PDF; exact pinned evaluation ranges and synthesis mapping pending.')
ON DUPLICATE KEY UPDATE gripper_id = hand_joints.gripper_id;

INSERT INTO metric_definitions (`metric_name`, `dataset_code`, `source_field`, `meaning`, `metric_unit`, `preferred_direction`, `invalid_sentinel`, `documented_threshold`, `positives_only`, `evaluation_method`) VALUES
('acronym_object_in_gripper', 'acronym', 'grasps/qualities/flex/object_in_gripper', 'Simulated object remains in gripper', NULL, 'binary', NULL, NULL, 0, 'FleX simulation'),
('acronym_object_motion_during_closing_linear', 'acronym', 'grasps/qualities/flex/object_motion_during_closing_linear', 'Source motion field; not a quality score', NULL, 'none', NULL, NULL, 0, 'FleX simulation'),
('acronym_object_motion_during_closing_angular', 'acronym', 'grasps/qualities/flex/object_motion_during_closing_angular', 'Source motion field; not a quality score', NULL, 'none', NULL, NULL, 0, 'FleX simulation'),
('acronym_object_motion_during_shaking_linear', 'acronym', 'grasps/qualities/flex/object_motion_during_shaking_linear', 'Source motion field; not a quality score', NULL, 'none', NULL, NULL, 0, 'FleX simulation'),
('acronym_object_motion_during_shaking_angular', 'acronym', 'grasps/qualities/flex/object_motion_during_shaking_angular', 'Source motion field; not a quality score', NULL, 'none', NULL, NULL, 0, 'FleX simulation'),
('dexnet21_supervisor_label', 'dexnet21', 'labels', '1 means supervisor planned the grasp; not success', NULL, 'binary', NULL, NULL, 0, 'Dex-Net 2.0 supervisor'),
('dexnet21_robust_epsilon', 'dexnet21', 'grasp_metrics', 'Robust epsilon; raw value', NULL, 'higher', NULL, 0.002, 0, 'robust_ferrari_canny; friction_coef 0.5'),
('dexnet21_grasp_collision_metrics', 'dexnet21', 'grasp_collision_metrics', 'Undocumented raw metric; not a collision flag', NULL, 'none', NULL, NULL, 0, 'Not documented'),
('bodex_sim_pass_6dir', 'bodex', 'membership in succ_collect', 'Released positives only; object stayed within 5 cm and 15 degrees during six-direction test', NULL, 'binary', NULL, NULL, 1, 'MuJoCo; protocol mass unconfirmed')
ON DUPLICATE KEY UPDATE metric_name = metric_definitions.metric_name;

INSERT INTO simulation_protocols (`protocol_id`, `metric_name`, `protocol_role`, `source_reference`, `object_mass_kg`, `mass_status`, `translation_threshold_m`, `rotation_threshold_deg`, `hold_seconds`, `protocol_parameters`) VALUES
('bodex_fc_paper', 'bodex_sim_pass_6dir', 'paper', 'BODex paper section V', 0.03, 'unconfirmed', 0.05, 15, 3, '{"directions":6,"gravity_m_s2":9.8,"duration_relation":"more than"}'),
('dexgraspbench_fc_main_d9ea6cf', 'bodex_sim_pass_6dir', 'code_main', 'DexGraspBench main d9ea6cf', 0.1, 'unconfirmed', 0.05, 15, 2, '{"directions":6,"load":"external force"}'),
('dexgraspbench_fc_baseline_9c961a4', 'bodex_sim_pass_6dir', 'code_baseline', 'DexGraspBench baseline 9c961a4', 0.03, 'unconfirmed', 0.05, 15, 2, '{"directions":6,"load":"external force"}')
ON DUPLICATE KEY UPDATE protocol_id = simulation_protocols.protocol_id;

INSERT INTO validity_checks (`check_code`, `dataset_scope`, `check_origin`, `scene_specific`, `description`) VALUES
('load_pose_finite', 'all', 'load_time', 0, 'All pose numbers finite across all stages'),
('load_rotation_orthonormal', 'acronym', 'load_time', 0, 'Maximum orthonormal and determinant deviations <= 1e-4'),
('load_planar_params_complete', 'dexnet21', 'load_time', 0, 'All six planar parameters present'),
('bodex_quat_unit_norm', 'bodex', 'load_time', 0, 'All three quaternion norms within 1e-4 of one'),
('bodex_squeeze_identity', 'bodex', 'load_time', 0, 'Squeeze root exactly equals grasp root; joint extrapolation within 1e-6 rad'),
('bodex_joints_within_mjcf_limits', 'bodex', 'load_time', 0, 'Pregrasp and grasp joint angles within evaluation limits +/- 1e-6 rad'),
('bodex_scene_path_matches_file', 'bodex', 'load_time', 0, 'Scene path equals expected object/variant path')
ON DUPLICATE KEY UPDATE check_code = validity_checks.check_code;

COMMIT;
-- Expected rows: 3 sources, 5 grippers, 3 hands, 54 joints, 9 metrics, 3 protocols, 7 checks.
