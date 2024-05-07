"""Simulates a robot following a defined trajectory"""

import numpy as np

from sim_params import SimParams, TrajectoryCntrlParams
from trajectory import Trajectory, get_position, get_derivative


def input_output_cntrl() -> tuple[float, float]:
    """Given vehicle state and trajectory information, return velocity commands using
    input/output control.

    Args:
        None

    Returns:
        (vd, wd): desired velocity and angular velocity
    """
    print("Implement")


def dynamic_feedback_cntrl(
    time: float,
    state: np.ndarray,
    deriv: np.ndarray,
    sim_params: SimParams,
    vd_prev: float,
) -> tuple[float, float]:
    """Given vehicle state and trajectory information, return velocity commands using
    dynamic feedback control.

    Args:
        time: current time
        state: current robot state
        deriv: current robot derivatives
        sim_params: sim params
        vd_prev: previous desired velocity

    Returns:
        (vd, wd): desired velocity and angular velocity
    """
    # Initialize variables
    traj_pos = get_position(trajectory=sim_params.trajectory, time=time)
    traj_veloc = get_derivative(
        trajectory=sim_params.trajectory, time=time, derivative_num=1
    )
    traj_accel = get_derivative(
        trajectory=sim_params.trajectory, time=time, derivative_num=2
    )

    robot_pos = np.array([[state.item(0)], [state.item(1)]])
    robot_veloc = np.array([[deriv.item(0)], [deriv.item(1)]])
    robot_veloc_scalar = np.linalg.norm(robot_veloc)

    # Calculate robot acceleration [x_val, y_val]^T
    desired_accel = (
        traj_accel
        - sim_params.cntrl_params.prop_gain * (robot_pos - traj_pos)
        - sim_params.cntrl_params.derivative_gain * (robot_veloc - traj_veloc)
    )

    robot_theta = state.item(2)

    matrix = np.array(
        [
            [np.cos(robot_theta), np.sin(robot_theta)],
            [
                -(1 / robot_veloc_scalar) * np.sin(robot_theta),
                (1 / robot_veloc_scalar) * np.cos(robot_theta),
            ],
        ]
    )

    # Calculate control inputs with acceleration [desired_accel_scalar, desired_angular_veloc]^T
    control_input_with_accel = matrix @ desired_accel
    desired_accel_scalar = control_input_with_accel.item(0)
    desired_angular_veloc = control_input_with_accel.item(1)

    desired_veloc = vd_prev + desired_accel_scalar * sim_params.timestep

    return (desired_veloc, desired_angular_veloc)
