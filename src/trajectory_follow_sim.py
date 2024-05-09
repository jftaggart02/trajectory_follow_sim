"""Simulates a robot following a defined trajectory."""

import numpy as np
import matplotlib.pyplot as plt

from sim_params import SimParams, CntrlType
from trajectory import get_position, get_derivative


def input_output_cntrl(
    time: float, state: np.ndarray, sim_params: SimParams
) -> tuple[float, float]:
    """Given vehicle state and trajectory information, return velocity commands using
    input/output control.

    Args:
        time: current time
        state: current robot state [x, y, theta]^T
        deriv: current robot derivatives (d/dt)[x, y, theta]^T
        sim_params: trajectory, timestep, and control params

    Returns:
        (vd, wd): desired velocity and angular velocity
    """
    # Extract trajectory position and velocity
    traj_pos = get_position(trajectory=sim_params.trajectory, time=time)
    traj_veloc = get_derivative(
        trajectory=sim_params.trajectory, time=time, derivative_num=1
    )

    # Extract robot position and angle
    robot_pos = np.array([[state.item(0)], [state.item(1)]])
    robot_theta = state.item(2)

    # Create matrix for converting goal vector to control inputs
    matrix = np.array(
        [
            [np.cos(robot_theta), np.sin(robot_theta)],
            [
                -(1 / sim_params.cntrl_params.point_distance) * np.sin(robot_theta),
                (1 / sim_params.cntrl_params.point_distance) * np.cos(robot_theta),
            ],
        ]
    )

    # Calculate point location
    point_location = robot_pos + sim_params.cntrl_params.point_distance * np.array(
        [[np.cos(robot_theta)], [np.sin(robot_theta)]]
    )

    # Calculate goal vector
    goal_vector = traj_veloc - sim_params.cntrl_params.prop_gain * (
        point_location - traj_pos
    )

    # Convert goal vector to control inputs
    control_inputs = matrix @ goal_vector

    vd = control_inputs.item(0)
    wd = control_inputs.item(1)

    return (vd, wd)


def input_output_cntrl_zero_error(
    time: float,
    state: np.ndarray,
    sim_params: SimParams,
    divide_by_zero_tolerance: float = 0.01,
) -> tuple[float, float]:
    """Given vehicle state and trajectory information, return velocity commands using
    input/output control with zero error.

    Args:
        time: current time
        state: current robot state [x, y, theta]^T
        deriv: current robot derivatives (d/dt)[x, y, theta]^T
        sim_params: trajectory, timestep, and control params

    Returns:
        (vd, wd): desired velocity and angular velocity
    """
    # Extract trajectory position and derivatives
    traj_pos = get_position(trajectory=sim_params.trajectory, time=time)
    traj_veloc = get_derivative(
        trajectory=sim_params.trajectory, time=time, derivative_num=1
    )
    traj_accel = get_derivative(
        trajectory=sim_params.trajectory, time=time, derivative_num=2
    )

    # Remap trajectory
    traj_veloc_x = traj_veloc.item(0)
    traj_veloc_y = traj_veloc.item(1)
    traj_theta = np.arctan2(traj_veloc_y, traj_veloc_x)
    traj_pos_remap = traj_pos + sim_params.cntrl_params.point_distance * np.array(
        [[np.cos(traj_theta)], [np.sin(traj_theta)]]
    )

    traj_vd = np.linalg.norm(traj_veloc)
    traj_accel_x = traj_accel.item(0)
    traj_accel_y = traj_accel.item(1)
    # Be careful to avoid divide by zero error
    if np.abs(traj_vd) > divide_by_zero_tolerance:
        traj_wd = (traj_veloc_x * traj_accel_y - traj_veloc_y * traj_accel_x) / (
            traj_vd**2
        )
    else:
        traj_wd = 0.0

    remap_matrix = np.array(
        [
            [
                np.cos(traj_theta),
                -sim_params.cntrl_params.point_distance * np.sin(traj_theta),
            ],
            [
                np.sin(traj_theta),
                sim_params.cntrl_params.point_distance * np.cos(traj_theta),
            ],
        ]
    )
    traj_veloc_remap = remap_matrix @ np.array([[traj_vd], [traj_wd]])

    # Extract robot position and orientation
    robot_pos = np.array([[state.item(0)], [state.item(1)]])
    robot_theta = state.item(2)

    # Create matrix for converting goal vector to control inputs
    matrix = np.array(
        [
            [np.cos(robot_theta), np.sin(robot_theta)],
            [
                -(1 / sim_params.cntrl_params.point_distance) * np.sin(robot_theta),
                (1 / sim_params.cntrl_params.point_distance) * np.cos(robot_theta),
            ],
        ]
    )

    # Calculate point location
    point_location = robot_pos + sim_params.cntrl_params.point_distance * np.array(
        [[np.cos(robot_theta)], [np.sin(robot_theta)]]
    )

    # Calculate goal vector using remapped trajectory position and velocity
    goal_vector = traj_veloc_remap - sim_params.cntrl_params.prop_gain * (
        point_location - traj_pos_remap
    )

    # Calculate control inputs using the goal vector
    control_inputs = matrix @ goal_vector

    vd = control_inputs.item(0)
    wd = control_inputs.item(1)

    return (vd, wd)


def dynamic_feedback_cntrl(
    time: float,
    state: np.ndarray,
    deriv: np.ndarray,
    sim_params: SimParams,
    vd_prev: float,
    divide_by_zero_tolerance: float = 0.01,
) -> tuple[float, float]:
    """Given vehicle state and trajectory information, return velocity commands using
    dynamic feedback control.

    Args:
        time: current time
        state: current robot state [x, y, theta]^T
        deriv: current robot derivatives (d/dt)[x, y, theta]^T
        sim_params: trajectory, timestep, and control params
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
    robot_theta = state.item(2)

    # Calculate desired robot acceleration [x_val, y_val]^T
    desired_accel = (
        traj_accel
        - sim_params.cntrl_params.prop_gain * (robot_pos - traj_pos)
        - sim_params.cntrl_params.derivative_gain * (robot_veloc - traj_veloc)
    )

    # Calculate control inputs, keeping in mind that there will be a divide by zero error if
    # robot_veloc_scalar is around 0.0
    if np.abs(robot_veloc_scalar) > divide_by_zero_tolerance:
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

        # Calculate desired velocity using desired acceleration
        desired_veloc = vd_prev + desired_accel_scalar * sim_params.timestep

        return (desired_veloc, desired_angular_veloc)

    # Elif np.abs(robot_veloc_scalar) < divide_by_zero_tolerance:
    #   Get the robot moving. Once the robot's moving a little bit, then we get rid of the divide
    #   by zero issue.
    desired_accel_scalar = np.linalg.norm(desired_accel)

    desired_veloc = vd_prev + desired_accel_scalar * sim_params.timestep

    desired_angular_veloc = 0.0

    return (desired_veloc, desired_angular_veloc)


def update_state(
    sim_params: SimParams,
    curr_state: np.ndarray,
    curr_deriv: np.ndarray,
    curr_time: float,
    vd_prev: float,
) -> tuple[np.ndarray, np.ndarray, float, float]:
    """Update the state of the vehicle assuming simple unicycle model.

    Args:
        sim_params: simulation parameters
        curr_state: current vehicle state
        curr_deriv: current vehicle derivatives
        curr_time: current time
        vd_prev: value of vd calculated during previous iteration

    Returns:
        (np.ndarray, np.ndarray, float, float): next state, next derivatives, next time, and
        vd calculated during this iteration
    """
    # Calculate control inputs
    if sim_params.cntrl_params.control_method == CntrlType.DYNAMIC_FEEDBACK:
        (vd, wd) = dynamic_feedback_cntrl(
            time=curr_time,
            state=curr_state,
            deriv=curr_deriv,
            sim_params=sim_params,
            vd_prev=vd_prev,
        )
    elif sim_params.cntrl_params.control_method == CntrlType.INPUT_OUTPUT_ZERO_ERROR:
        (vd, wd) = input_output_cntrl_zero_error(
            time=curr_time, state=curr_state, sim_params=sim_params
        )
    else:
        (vd, wd) = input_output_cntrl(
            time=curr_time, state=curr_state, sim_params=sim_params
        )

    # Saturate velocity to max velocity of robot
    if vd > sim_params.cntrl_params.max_velocity:
        vd = sim_params.cntrl_params.max_velocity
    elif vd < -sim_params.cntrl_params.max_velocity:
        vd = -sim_params.cntrl_params.max_velocity

    # Calculate derivatives and update state
    theta = curr_state.item(2)
    next_deriv = np.array([[vd * np.cos(theta)], [vd * np.sin(theta)], [wd]])
    next_state = curr_state + next_deriv * sim_params.timestep
    next_time = curr_time + sim_params.timestep

    return (next_state, next_deriv, next_time, vd)


def simulate(sim_params: SimParams) -> list[np.ndarray]:
    """Simulate a robot following a trajectory given sim params.

    Args:
        sim_params: simulation parameters

    Returns:
        list[np.ndarray]: a list of the robot's states throughout the simulation
    """
    # Initialize variables
    curr_state = sim_params.initial_state
    curr_deriv = sim_params.initial_deriv
    curr_time = 0.0
    vd_prev = 0.0

    state_log = []

    # Log the initial state
    state_log.append(curr_state)

    while curr_time <= sim_params.duration:
        # Calculate the next state using the current state
        (curr_state, curr_deriv, curr_time, vd_prev) = update_state(
            sim_params=sim_params,
            curr_state=curr_state,
            curr_deriv=curr_deriv,
            curr_time=curr_time,
            vd_prev=vd_prev,
        )

        # Log the next state
        state_log.append(curr_state)

    return state_log


def plot_simulation(sim_params: SimParams, state_log: list[np.ndarray]) -> None:
    """Given a list of robot states and the desired trajectory, plot the
    robot following the trajectory.

    Args:
        sim_params: desired trajectory, sim timestep, and other sim params
        state_log: list of robot states
    """
    fig = plt.figure()
    ax = fig.add_subplot()
    ax.set_xlabel("x_position")
    ax.set_ylabel("y_position")

    # Plot the desired trajectory
    xs = []
    ys = []

    for position in sim_params.trajectory.positions:
        xs.append(position.item(0))
        ys.append(position.item(1))

    ax.scatter(x=xs, y=ys, s=1, c="#034efc")

    # Plot the vehicle trajectory
    xs = []
    ys = []

    for state in state_log:
        xs.append(state.item(0))
        ys.append(state.item(1))

    ax.scatter(x=xs, y=ys, s=1, c="#fc4903")

    plt.show()


def simulate_and_plot(sim_params: SimParams) -> None:
    """Simulates the robot following the trajectory and plots the results.

    Args:
        sim_params: simulation parameters
    """
    state_log = simulate(sim_params=sim_params)
    plot_simulation(sim_params=sim_params, state_log=state_log)
