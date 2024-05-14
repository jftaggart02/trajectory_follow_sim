"""Simulates a robot following a defined trajectory."""

import time as pytime
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from trajectory_follow_sim.sim_params import SimParams, CntrlType, PlotParams
from trajectory_follow_sim.trajectory import get_position, get_derivative, Trajectory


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
        tuple[float, float]: (vd, wd)
            vd: desired velocity
            wd: desired angular velocity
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


def input_output_cntrl_zero_error(  # pylint:disable=too-many-locals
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
        tuple[float, float]: (vd, wd)
            vd: desired velocity
            wd: desired angular velocity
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


def dynamic_feedback_cntrl(  # pylint:disable=too-many-arguments, too-many-locals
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
        tuple[float, float]: (vd, wd)
            vd: desired velocity
            wd: desired angular velocity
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
    # Start timer
    print("Starting simulation...")
    start_time = pytime.time()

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

    # End timer
    end_time = pytime.time()
    elapsed_time = round(end_time - start_time, 3)
    print("Simulation ended. Elapsed time: " + str(elapsed_time) + " seconds.")

    return state_log


def auto_graph_scale(
    trajectory: Trajectory, initial_state: np.ndarray, padding: float = 10.0
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Auto generates graph scale based on trajectory and robot initial position

    Args:
        trajectory: trajectory to search
        initial_state: initial position of robot
        padding: how much padding to add to the edges (percentage)

    Returns:
        ((float, float),(float, float)): ((min x, max x),(min y, max y))
    """
    # Search for max and min x and y values along the trajectory
    max_x = trajectory.positions[0].item(0)
    max_y = trajectory.positions[0].item(1)
    min_x = trajectory.positions[0].item(0)
    min_y = trajectory.positions[0].item(1)
    for position in trajectory.positions:
        if position.item(0) > max_x:
            max_x = position.item(0)
        if position.item(1) > max_y:
            max_y = position.item(1)
        if position.item(0) < min_x:
            min_x = position.item(0)
        if position.item(1) < min_y:
            min_y = position.item(1)

    # Account for initial state of robot
    initial_state_x = initial_state.item(0)
    initial_state_y = initial_state.item(1)

    if initial_state_x > max_x:
        max_x = initial_state_x
    if initial_state_x < min_x:
        min_x = initial_state_x
    if initial_state_y > max_y:
        max_y = initial_state_y
    if initial_state_y < min_y:
        min_y = initial_state_y

    # Make the rectangular area a square
    delta_x = max_x - min_x
    delta_y = max_y - min_y

    if delta_x > delta_y:
        max_y += (delta_x - delta_y) / 2
        min_y -= (delta_x - delta_y) / 2
    elif delta_y > delta_x:
        max_x += (delta_y - delta_x) / 2
        min_x -= (delta_y - delta_x) / 2

    # Add 10% padding around the square
    delta_x = max_x - min_x
    padding_amount = delta_x * (padding / 100)

    max_x += padding_amount
    min_x -= padding_amount
    max_y += padding_amount
    min_y -= padding_amount

    return ((min_x, max_x), (min_y, max_y))


def plot_simulation(
    sim_params: SimParams, plot_params: PlotParams, state_log: list[np.ndarray]
) -> None:
    """Given a list of robot states and the desired trajectory, plot the
    robot following the trajectory.

    Args:
        sim_params: desired trajectory, sim timestep, and other sim params
        plot_params: plotting parameters
        state_log: list of robot states
    """
    print("Displaying plot...")

    # Set graph scale automatically if specified
    if plot_params.auto_scale is True:
        x_scale, y_scale = auto_graph_scale(
            trajectory=sim_params.trajectory,
            initial_state=sim_params.initial_state,
            padding=plot_params.padding,
        )
        print("Auto graph scale: " + str((x_scale, y_scale)))
    else:
        x_scale = plot_params.x_scale
        y_scale = plot_params.y_scale

    # Create the figure and subplot
    fig = plt.figure(figsize=(10, 10))
    ax = fig.add_subplot()
    ax.set_xlabel("x_position")
    ax.set_xlim(x_scale)
    ax.set_ylabel("y_position")
    ax.set_ylim(y_scale)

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

    print("Plot closed.")


def simulate_and_plot(sim_params: SimParams, plot_params: PlotParams) -> None:
    """Simulates the robot following the trajectory and plots the results.

    Args:
        sim_params: simulation parameters
        plot_params: plotting parameters
    """
    state_log = simulate(sim_params=sim_params)
    plot_simulation(sim_params=sim_params, plot_params=plot_params, state_log=state_log)


def animate_simulation(
    plot_params: PlotParams,
    sim_params: SimParams,
    state_log: list[np.ndarray],
) -> None:
    """Display a graph that plots the robot's trajectory in real time.

    Args:
        plot_params: parameters for plotting
        sim_params: simulation parameters
        state_log: list of robot states [x, y, theta]^T
    """
    print("Starting animation...")

    # Set graph scale automatically if specified
    if plot_params.auto_scale is True:
        x_scale, y_scale = auto_graph_scale(
            trajectory=sim_params.trajectory,
            initial_state=sim_params.initial_state,
            padding=plot_params.padding,
        )
    else:
        x_scale = plot_params.x_scale
        y_scale = plot_params.y_scale

    # Convert refresh rate to plot skipping rate
    skipping_rate = np.rint(1 / (plot_params.refresh_rate * sim_params.timestep))
    skipping_rate = int(skipping_rate)

    # x and y values of the robot's state to be displayed on the graph
    position_values: tuple[list[float], list[float]] = ([], [])

    # Creating the initial plot
    fig = plt.figure(figsize=(10, 10))
    ax = fig.add_subplot()

    # Collect position data for desired trajectory
    desired_traj_xs = []
    desired_traj_ys = []
    for position in sim_params.trajectory.positions:
        desired_traj_xs.append(position.item(0))
        desired_traj_ys.append(position.item(1))

    def update(frame: int, xs: list[float], ys: list[float]) -> None:
        """Incrementally plot the trajectory of the robot.

        Called over and over again until there's no more data to plot
        """
        i = skipping_rate * frame

        # Add to the robot's trajectory data
        xs.append(state_log[i].item(0))
        ys.append(state_log[i].item(1))

        # Update the robot's current position and orientation
        robot_state = state_log[i]

        # Redraw the graph using the new data
        ax.clear()
        #   Creating the plot and setting the scale and axis lables
        ax.set_xlabel("x")
        ax.set_xlim(x_scale)
        ax.set_ylabel("y")
        ax.set_ylim(y_scale)
        #   Plot the desired trajectory (blue)
        ax.scatter(x=desired_traj_xs, y=desired_traj_ys, s=1, c="#034efc")
        #   Plot the robot's trajectory up to the current time (red)
        ax.scatter(xs, ys, s=1, c="#fc4903")
        #   Plot the robot's current location as an arrow
        arrow_len = plot_params.robot_arrow_length
        arrow_tip_x = robot_state.item(0) + arrow_len * np.cos(robot_state.item(2))
        arrow_tip_y = robot_state.item(1) + arrow_len * np.sin(robot_state.item(2))
        ax.annotate(
            "",
            xy=(arrow_tip_x, arrow_tip_y),
            xytext=(robot_state.item(0), robot_state.item(1)),
            arrowprops={"width": 4, "headwidth": 8, "facecolor": "red"},
        )

    anim = FuncAnimation(  # pylint:disable=unused-variable
        fig,
        update,  # type: ignore[arg-type]
        frames=int((len(state_log) - 1) / skipping_rate),
        fargs=(position_values[0], position_values[1]),
        interval=sim_params.timestep * 1000 * skipping_rate,
        repeat=False,
    )
    plt.show()
    print("Animation closed.")


def simulate_and_animate(sim_params: SimParams, plot_params: PlotParams) -> None:
    """Simulates the robot following the trajectory and animates the results.

    Args:
        sim_params: simulation parameters
        plot_params: plotting parameters
    """
    state_log = simulate(sim_params=sim_params)

    animate_simulation(
        plot_params=plot_params, sim_params=sim_params, state_log=state_log
    )
