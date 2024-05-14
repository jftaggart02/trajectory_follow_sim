"""Trajectory definition and related functions"""

import time as pytime
from dataclasses import dataclass
import numpy as np
from scipy.special import ellipeinc


# GENERAL TRAJECTORY FUNCTIONS


@dataclass
class Trajectory:
    """Definition of trajectory. The trajectory contains positions and derivatives at every point
    in time.

    Attributes:
        positions(list[ndarray]): list of [x, y, time]^T
        derivs(dict[int, list[ndarray]]): keys represent derivative number and values are
        lists of [x_val, y_val, time]^T
    """

    positions: list[np.ndarray]
    derivs: dict[int, list[np.ndarray]]


def get_position(trajectory: Trajectory, time: float) -> np.ndarray:
    """Return the position along the trajectory at the given time.

    Args:
        trajectory: trajectory to search
        time: time along the trajectory

    Returns:
        ndarray: position along the trajectory [x, y]^T
    """
    if len(trajectory.positions) != 0:
        # Find point with the time value closest to given time
        min_diff = np.abs(time - trajectory.positions[0].item(2))
        closest_point = trajectory.positions[0]
        for point in trajectory.positions:
            diff = np.abs(time - point.item(2))
            if diff < min_diff:
                min_diff = diff
                closest_point = point

        return np.array([[closest_point.item(0)], [closest_point.item(1)]])

    # If there are no positions in the trajectory
    raise ValueError("No positions in trajectory!")


def print_positions(trajectory: Trajectory) -> None:
    """Debug function. Prints all positions and times along a given trajectory.

    Args:
        trajectory: trajectory to print
    """
    for point in trajectory.positions:
        print(
            "x: "
            + str(point.item(0))
            + ", y: "
            + str(point.item(1))
            + ", t: "
            + str(point.item(2))
        )


def get_derivative(
    trajectory: Trajectory, time: float, derivative_num: int = 1
) -> np.ndarray:
    """Return the derivative along the trajectory at the given time.

    Args:
        trajectory: trajectory to search
        time: time along the trajectory
        derivative_num: which derivative of the trajectory to search

    Returns:
        ndarray: numpy column vector [x_val, y_val]^T
    """
    if not derivative_num in trajectory.derivs.keys():
        raise ValueError("Invalid derivative number!")

    if len(trajectory.derivs[derivative_num]) != 0:
        # Find point with the time value closest to given time
        min_diff = np.abs(time - trajectory.derivs[derivative_num][0].item(2))
        closest_point = trajectory.derivs[derivative_num][0]
        for point in trajectory.derivs[derivative_num]:
            diff = np.abs(time - point.item(2))
            if diff < min_diff:
                min_diff = diff
                closest_point = point

        return np.array([[closest_point.item(0)], [closest_point.item(1)]])

    # If there are no derivatives in the trajectory
    raise ValueError("No derivatives in trajectory!")


def print_derivatives(trajectory: Trajectory, derivative_num: int) -> None:
    """Debug function. Prints the values, times, and norms of all derivatives in a trajectory

    Args:
        trajectory: trajectory containing the derivatives to print
        derivative_num: which derivative of the trajectory to print
    """
    for point in trajectory.derivs[derivative_num]:
        abs_value = np.linalg.norm(np.array([[point.item(0)], [point.item(1)]]))
        print(
            "x: "
            + str(point.item(0))
            + ", y: "
            + str(point.item(1))
            + ", t: "
            + str(point.item(2))
            + ", abs: "
            + str(abs_value)
        )


def differentiate_at_point(
    curr_point: np.ndarray,
    prev_point: np.ndarray = None,
    next_point: np.ndarray = None,
) -> np.ndarray:
    """Numerically calculate the derivative at a trajectory point.

    Args:
        curr_point: the point to calculate the derivative at
        prev_point: a point at the time just before the current time
        next_point: a point at the time just after the current time

    Returns:
        ndarray: the derivative at the point [x_val, y_val, time]^T
    """
    # Error handling
    if prev_point is None and next_point is None:
        raise ValueError("To calculate derivative, at least 2 points are needed.")

    # If previous point is known, calculate previous derivative
    if prev_point is not None:
        curr_pos = np.array([[curr_point.item(0)], [curr_point.item(1)]])
        prev_pos = np.array([[prev_point.item(0)], [prev_point.item(1)]])
        curr_time = curr_point.item(2)
        prev_time = prev_point.item(2)

        d_prev = (curr_pos - prev_pos) / (curr_time - prev_time)

    # If next point is known, calculate next derivative
    if next_point is not None:
        curr_pos = np.array([[curr_point.item(0)], [curr_point.item(1)]])
        next_pos = np.array([[next_point.item(0)], [next_point.item(1)]])
        curr_time = curr_point.item(2)
        next_time = next_point.item(2)

        d_next = (next_pos - curr_pos) / (next_time - curr_time)

    # If both are known, calculate average derivative
    if prev_point is not None and next_point is not None:
        d_avg = (d_prev + d_next) / 2

    # Set dx and dy according to which points are known
    if prev_point is None:
        derivative = d_next
    elif next_point is None:
        derivative = d_prev
    else:
        derivative = d_avg

    derivative_with_time = np.array(
        [[derivative.item(0)], [derivative.item(1)], [curr_point.item(2)]]
    )

    # Return the derivative
    return derivative_with_time


def calculate_trajectory_derivative(
    trajectory_points: list[np.ndarray],
) -> list[np.ndarray]:
    """Calculates the derivative at every point along the trajectory

    Args:
        trajectory_points: list of points [x, y, time]^T

    Returns:
        list[ndarray]: list of derivatives [x_val, y_val, time]^T
    """
    num_points = len(trajectory_points)

    derivatives: list[np.ndarray] = []

    idx: int = 0
    while idx < num_points:
        curr_point = trajectory_points[idx]
        # For the first point, there is no previous point
        if idx == 0:
            prev_point = None
            next_point = trajectory_points[idx + 1]
        # For the last point, there is no next point
        elif idx == num_points - 1:
            next_point = None
            prev_point = trajectory_points[idx - 1]
        # For the rest of the points, the next and previous points are known
        else:
            next_point = trajectory_points[idx + 1]
            prev_point = trajectory_points[idx - 1]

        derivative = differentiate_at_point(
            curr_point=curr_point, next_point=next_point, prev_point=prev_point
        )

        derivatives.append(derivative)

        idx += 1

    return derivatives


def auto_calculate_derivatives(
    trajectory: Trajectory, num_derivatives: int
) -> Trajectory:
    """Automatically calculates specified number of derivatives for a given trajectory

    Args:
        trajectory: trajectory object containing positions at points in time
        num_derivatives: number of derivatives of the position to calculate at each point

    Returns:
        Trajectory: trajectory object containing positions and derivatives at each point in time
    """
    # Error handling
    if num_derivatives < 1:
        raise ValueError("num_derivatives must be 1 or greater")

    # Initialize trajectory
    new_trajectory = Trajectory(positions=trajectory.positions, derivs={})

    # Calculate first derivative
    new_trajectory.derivs[1] = calculate_trajectory_derivative(
        trajectory_points=new_trajectory.positions
    )

    # Calculate second and higher derivatives
    for idx in range(2, num_derivatives + 1):
        new_trajectory.derivs[idx] = calculate_trajectory_derivative(
            trajectory_points=new_trajectory.derivs[idx - 1]
        )

    # Return new trajectory with derivatives
    return new_trajectory


# SIN TRAJECTORY FUNCTIONS


@dataclass
class SinWaveParams:
    """Params for defining a sine wave in 2D space.

    Attributes:
        start_position(numpy.ndarray): starting position [x, y]^T of sine wave (meters)
        amplitude(float): amplitude of sine wave (meters)
        x_distance(float): distance of sine wave along the x-axis (meters)
        angular_freq(float): angular frequency of sine wave (rad/s)
    """

    start_position: np.ndarray
    amplitude: float = 1.0
    x_distance: float = 1.0
    angular_freq: float = 1.0


def compute_sin_arc_len(
    theta: float, amplitude: float = 1.0, angular_freq: float = 1.0
) -> float:
    """Compute the arc length of a sine wave from 0 to theta

    Args:
        theta: input to the sine wave function
        amplitude: amplitude of sine wave
        angular_freq: angular frequency of sine wave

    Returns:
        float: arc length of the sine wave
    """
    m = amplitude**2 / ((1 / angular_freq**2) + amplitude**2)
    return np.sqrt(1 / angular_freq**2 + amplitude**2) * ellipeinc(
        angular_freq * theta, m
    )


def inverse_sin_arc_len(
    arclen: float,
    amplitude: float = 1.0,
    angular_freq: float = 1.0,
    accuracy: float = 4,
) -> float:
    """Given arc length of a sine wave from 0 to theta, compute theta

    COMPUTATIONALLY DEMANDING!

    Args:
        arclen: arc length used to solve for theta
        amplitude: amplitude of sine wave
        angular_freq: angular frequency of sine wave
        accuracy: theta will be accurate to this number of decimal places

    Returns:
        float: the input to the sine wave that produces the given arc length
    """
    # Calculate resolution given accuracy
    resolution = 1.0
    for _ in range(0, accuracy + 1):
        resolution = resolution / 10

    theta = 0.0
    arclen_computed = 0.0
    while arclen_computed < arclen:
        arclen_computed = compute_sin_arc_len(
            theta=theta, amplitude=amplitude, angular_freq=angular_freq
        )
        theta += resolution

    return theta


def inverse_sin_arc_len_fast(
    arclen: float,
    start_theta: float = 0.0,
    amplitude: float = 1.0,
    angular_freq: float = 1.0,
    accuracy: float = 4,
) -> float:
    """Given arc length of a sine wave from 0 to theta, compute theta

    If used in the correct context, can be less computationally demanding than inverse_sin_arc_len

    Args:
        arclen: given arc length of a sine wave from 0 to theta, this function computes theta
        start_theta: theta starts from here and increments until the correct arc length is achieved
        amplitude: amplitude of sine wave
        angular_freq: angular frequency of sine wave
        accuracy: theta will be accurate to this number of decimal places

    Returns:
        float: the input to the sine wave that produces the given arc length
    """
    # Calculate resolution (the amount by which theta increments at each loop iteration)
    resolution = 1.0
    for _ in range(0, accuracy + 1):
        resolution = resolution / 10

    theta = start_theta
    arclen_computed = 0.0
    while arclen_computed < arclen:
        arclen_computed = compute_sin_arc_len(
            theta=theta, amplitude=amplitude, angular_freq=angular_freq
        )
        theta += resolution

    return theta


def create_sin_trajectory_no_derivs(
    sin_params: SinWaveParams,
    desired_velocity: float = 1.0,
    timestep: float = 0.01,
    start_time: float = 0.0,
) -> Trajectory:
    """Creates a sin wave trajectory (position and time at each point, no derivatives)

    Args:
        sin_params: sin wave params
        desired_velocity: desired velocity of trajectory in m/s
        timestep: timestep of trajectory in seconds
        start_time: when the trajectory starts in seconds

    Returns:
        Trajectory: sin wave trajectory
    """
    # Error handling
    if timestep < 0.0:
        raise ValueError("Invalid timestep. Cannot be negative!")

    if np.shape(sin_params.start_position) != (2, 1):
        raise ValueError("Invalid shape for start_position!")

    if desired_velocity < 0.0:
        raise ValueError("Negative desired velocity is not allowed!")

    # Initialize variables
    points: list[np.ndarray] = []
    current_time = 0.0
    current_distance = 0.0
    total_path_length = compute_sin_arc_len(
        theta=sin_params.x_distance,
        amplitude=sin_params.amplitude,
        angular_freq=sin_params.angular_freq,
    )
    previous_x = 0.0

    # Create the trajectory point-by-point
    while current_distance < total_path_length:
        # Compute how far we have traveled
        current_distance = desired_velocity * (current_time - start_time)

        # Compute where we are along x-axis
        current_x = inverse_sin_arc_len_fast(
            arclen=current_distance,
            amplitude=sin_params.amplitude,
            angular_freq=sin_params.angular_freq,
            start_theta=previous_x,
        )
        previous_x = current_x

        # Compute trajectory point and add it to a list
        new_point = np.array(
            [
                [current_x],
                [sin_params.amplitude * np.sin(sin_params.angular_freq * current_x)],
                [current_time],
            ]
        )
        points.append(new_point)

        # Increment time
        current_time += timestep

    # Add start_position to every point to shift the whole sine wave
    #   so the start of the sine wave coincides with start_position
    shifted_points: list[np.ndarray] = []
    for point in points:
        shifted_point = np.array(
            [
                [point.item(0) + sin_params.start_position.item(0)],
                [point.item(1) + sin_params.start_position.item(1)],
                [point.item(2)],
            ]
        )
        shifted_points.append(shifted_point)

    trajectory = Trajectory(positions=shifted_points, derivs={})
    return trajectory


def create_sin_trajectory(
    sin_params: SinWaveParams,
    desired_velocity: float = 1.0,
    timestep: float = 0.01,
    start_time: float = 0.0,
    num_derivatives: int = 1,
) -> Trajectory:
    """Creates a sin wave trajectory and the specified number of derivatives of the trajectory

    Args:
        sin_params: sin wave params
        desired_velocity: desired velocity of trajectory in m/s
        timestep: timestep of trajectory in seconds
        start_time: when the trajectory starts in seconds

    Returns:
        Trajectory: sin wave trajectory with derivatives
    """
    # Start a timer
    print("Creating trajectory...")
    timer_start = pytime.time()

    trajectory = create_sin_trajectory_no_derivs(
        sin_params=sin_params,
        desired_velocity=desired_velocity,
        timestep=timestep,
        start_time=start_time,
    )

    trajectory_w_derivs = auto_calculate_derivatives(
        trajectory=trajectory, num_derivatives=num_derivatives
    )

    # End the timer
    timer_end = pytime.time()
    elapsed_time = timer_end - timer_start
    print(
        "Finished creating trajectory. Elapsed time: "
        + str(round(elapsed_time, 3))
        + " seconds."
    )

    return trajectory_w_derivs
