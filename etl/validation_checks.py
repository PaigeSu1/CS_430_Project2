
import numpy as np


# --------------------------------------------------
# CHECK 1: FINITE CONFIGURATION VALUES
# --------------------------------------------------

def check_finite(pregrasp, grasp, squeeze):
    """
    Verify that all three configurations contain
    finite numerical values.
    """

    return bool(
        np.isfinite(pregrasp).all()
        and np.isfinite(grasp).all()
        and np.isfinite(squeeze).all()
    )


# --------------------------------------------------
# CHECK 2: QUATERNION UNIT NORM
# --------------------------------------------------

def check_quaternion(pregrasp, grasp, squeeze):
    """
    Verify that each orientation quaternion
    has a norm approximately equal to 1.
    """

    for configuration in [pregrasp, grasp, squeeze]:

        quaternion = configuration[3:7]

        norm = np.linalg.norm(quaternion)

        if not np.isclose(
            norm,
            1.0,
            atol=1e-4,
            rtol=0
        ):
            return False

    return True


# --------------------------------------------------
# CHECK 3: SQUEEZE IDENTITY
# --------------------------------------------------

def check_squeeze(pregrasp, grasp, squeeze):
    """
    Verify that the squeeze configuration follows
    the original BODex squeeze calculation.
    """

    # Root position and orientation must match.
    root_matches = np.array_equal(
        squeeze[:7],
        grasp[:7]
    )

    # Expected squeeze joint values.
    expected_joints = (
        2 * grasp[7:] - pregrasp[7:]
    )

    joints_match = np.allclose(
        squeeze[7:],
        expected_joints,
        atol=1e-6,
        rtol=0
    )

    return bool(root_matches and joints_match)


# --------------------------------------------------
# CHECK 4: EVALUATION JOINT LIMITS
# --------------------------------------------------

def check_joint_limits(
    pregrasp,
    grasp,
    lower_limits,
    upper_limits
):
    """
    Verify that pregrasp and grasp joint values
    fall within the verified evaluation limits.
    """

    lower = np.asarray(
        lower_limits,
        dtype=np.float64
    )

    upper = np.asarray(
        upper_limits,
        dtype=np.float64
    )

    # Ensure the reference limits are available.
    if not np.isfinite(lower).all():
        raise ValueError(
            "Missing lower joint limits."
        )

    if not np.isfinite(upper).all():
        raise ValueError(
            "Missing upper joint limits."
        )

    if lower.shape != upper.shape:
        raise ValueError(
            "Joint limit arrays do not match."
        )

    if np.any(lower > upper):
        raise ValueError(
            "Invalid joint limit range."
        )

    # Check pregrasp and grasp, not squeeze.
    for configuration in [pregrasp, grasp]:

        joints = configuration[7:]

        if len(joints) != len(lower):
            raise ValueError(
                "Incorrect number of joints."
            )

        if not np.all(
            joints >= lower - 1e-6
        ):
            return False

        if not np.all(
            joints <= upper + 1e-6
        ):
            return False

    return True


# --------------------------------------------------
# CHECK 5: SOURCE SCENE PATH
# --------------------------------------------------

def check_scene_path(actual_path, expected_path):
    """
    Verify that the original scene path matches
    the expected object and scale variant.
    """

    actual = str(actual_path).replace("\\", "/")

    expected = str(expected_path).replace("\\", "/")

    return actual == expected


# --------------------------------------------------
# MAIN VALIDATION FUNCTION
# --------------------------------------------------

def validate_grasp(
    pregrasp,
    grasp,
    squeeze,
    lower_limits,
    upper_limits,
    actual_scene_path,
    expected_scene_path
):
    """
    Execute all five required validity checks
    for one individual BODex grasp.

    Returns a dictionary containing the check
    names and their True or False outcomes.
    """

    # Convert values to double precision.
    pregrasp = np.asarray(
        pregrasp,
        dtype=np.float64
    )

    grasp = np.asarray(
        grasp,
        dtype=np.float64
    )

    squeeze = np.asarray(
        squeeze,
        dtype=np.float64
    )

    # Verify configuration dimensions.
    expected_width = 7 + len(lower_limits)

    for configuration in [pregrasp, grasp, squeeze]:

        if configuration.shape != (expected_width,):
            raise ValueError(
                "Incorrect configuration dimensions."
            )

    # Return all five validity outcomes.
    return {

        "load_pose_finite":
            check_finite(
                pregrasp,
                grasp,
                squeeze
            ),

        "bodex_quat_unit_norm":
            check_quaternion(
                pregrasp,
                grasp,
                squeeze
            ),

        "bodex_squeeze_identity":
            check_squeeze(
                pregrasp,
                grasp,
                squeeze
            ),

        "bodex_joints_within_mjcf_limits":
            check_joint_limits(
                pregrasp,
                grasp,
                lower_limits,
                upper_limits
            ),

        "bodex_scene_path_matches_file":
            check_scene_path(
                actual_scene_path,
                expected_scene_path
            )
    }
