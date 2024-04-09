"""Definition of Trajectory object and related functions"""

import numpy as np
import numpy.typing as npt
from scipy.special import ellipeinc


class TrajectoryDerivative:
    """Definition of derivative of 2D trajectory point."""

    def __init__(
        self,
        value: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
        derivative_number: int = 1,
    ) -> None:
        """
        Populate data struct with x value, y value, and derivative number.

        Args:
        - value: numpy column vector [x_value, y_value]^T
        - derivative_number: n means this struct represents nth derivative
        """
        # Reject values less than or equal to 0 for derivative_number
        if derivative_number <= 0:
            print("Error: invalid value for derivative_number. Defaulting to 1.")
            self._derivative_number = 1
        else:
            self._derivative_number = derivative_number

        # Reject values with incorrect shape
        if np.shape(value) != (2, 1):
            print("Error: invalid shape")
            self._value = np.zeros(shape=(2, 1))
        else:
            self._value = value

    def get_derivative_number(self) -> int:
        """Return the derivative number."""
        return self._derivative_number

    def get_value(self) -> npt.NDArray[np.float64]:
        """Return the value."""
        return self._value


class TrajectoryPoint:
    """Definition of 2D trajectory point and its derivatives."""

    def __init__(
        self,
        time: float = 0.0,
        position: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
        derivatives: list[TrajectoryDerivative] = None,
    ) -> None:
        """
        Initialize empty trajectory point.

        Args:
        - position: numpy column vector [x, y]^T
        - derivatives: list of derivatives
        """
        # Create array to store position and derivatives
        self._time = time

        # Reject values with incorrect shape
        if np.shape(position) != (2, 1):
            print("Error: invalid shape")
            self._position = np.zeros(shape=(2, 1))
        else:
            self._position = position

        if derivatives is None:
            self.derivatives: list[TrajectoryDerivative] = []
        else:
            self._derivatives = derivatives

    def get_time(self) -> float:
        """Return the time."""
        return self._time

    def get_position(self) -> npt.NDArray[np.float64]:
        """
        Return the position as numpy column vector [x, y]^T

        Args: none
        """
        return self._position

    def set_position(self, position: npt.NDArray[np.float64]) -> None:
        """
        Set the position of the point

        Args:
        - position: numpy column vector [x,y]^T representing position to set
        """

    def get_derivative(self, nth_derivative: int = 1) -> npt.NDArray[np.float64]:
        """
        Return the nth derivative of the position.

        Args:
        - nth_derivative: which derivative to return

        Returns:
        - Numpy column vector with derivative values [x_value, y_value]^T
        """
        for derivative in self._derivatives:
            if derivative.get_derivative_number() == nth_derivative:
                return derivative.get_value()

        # Error handling
        print("Error: could not return derivative")
        return np.zeros(shape=(2, 1))

    def add_derivative(
        self,
        value: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
        derivative_number: int = 1,
    ) -> None:
        """
        Add a derivative to this point.

        Args:
        - value: numpy column vector [x_value, y_value]^T
        - derivative_number: n means this function adds the nth derivative
        """
        derivative = TrajectoryDerivative(
            value=value, derivative_number=derivative_number
        )
        self._derivatives.append(derivative)


class Trajectory:
    """Definition of a time-indexed 2D trajectory and its derivatives"""

    def __init__(self):
        """Initialize empty trajectory"""
        self._points: list[TrajectoryPoint] = []

    def add_point(self, point: TrajectoryPoint = TrajectoryPoint()) -> None:
        """
        Add a point to the trajectory

        Args:
        - point: point to add to the trajectory
        """
        self._points.append(point)

    def get_position(self, time: float) -> npt.NDArray[np.float64]:
        """
        Return a position along the trajectory at a given time

        Args:
        - time: the time of the position
        """
        if len(self._points) != 0:
            # Find point with the time value closest to given time
            min_diff = np.abs(time - self._points[0].get_time())
            closest_point = self._points[0]
            for point in self._points:
                diff = np.abs(time - point.get_time())
                if diff < min_diff:
                    min_diff = diff
                    closest_point = point

            return closest_point.get_position()

        # If there are no points
        else:
            print("Error: no points in trajectory.")
            return np.zeros(shape=(2, 1))

    def get_derivative(
        self, time: float, derivative_number: int = 1
    ) -> npt.NDArray[np.float64]:
        """
        Return a derivative along the trajectory at a given time

        Args:
        - time: the time of the derivative
        - derivative_number: a value of n corresponds to nth derivative
        """
        if len(self._points) != 0:
            # Find point with the time value closest to given time
            min_diff = np.abs(time - self._points[0].get_time())
            closest_point = self._points[0]
            for point in self._points:
                diff = np.abs(time - point.get_time())
                if diff < min_diff:
                    min_diff = diff
                    closest_point = point

            return closest_point.get_derivative(nth_derivative=derivative_number)

        # If there are no points in trajectory
        else:
            print("Error: no points in trajectory.")
            return np.zeros(shape=(2, 1))

    def get_points(self) -> list[TrajectoryPoint]:
        """Return the list of points along the trajectory"""
        return self._points


def compute_sin_arc_len(
    theta: float, amplitude: float = 1.0, angular_freq: float = 1.0
):
    """
    Compute the arc length of a sine wave from 0 to theta

    Args:
    - theta: this function computes arc length from 0 to theta
    - amplitude: amplitude of sine wave
    - angular_freq: angular frequency of sine wave

    Returns:
    - arc length of the sine wave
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
    """
    Given arc length of a sine wave from 0 to theta, compute theta

    Args:
    - arclen: given arc length of a sine wave from 0 to theta, this function computes theta
    - amplitude: amplitude of sine wave
    - angular_freq: angular frequency of sine wave
    - accuracy: theta will be accurate to this number of decimal places

    Returns:
    - theta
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


def compute_spatial_index(
    current_time: float,
    path_length: float = 1.0,
    velocity_desired: float = 1.0,
    start_time: float = 0.0,
) -> float:
    """
    Given current time, output spatial index along the path.

    Args:
    - current_time: current time
    - path_length: total length of the path in meters
    - velocity_desired: desired velocity in m/s
    - start_time: start time in s

    Returns:
    - Spatial index. Unitless.
        - (distance from start to current location) / (total path length)
    """
    return (velocity_desired * (current_time - start_time)) / path_length


def create_sin_trajectory(
    x_distance: float,
    desired_velocity: float = 1.0,
    amplitude: float = 1.0,
    angular_freq: float = 1.0,
    start_position: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
    timestep: float = 0.01,
    start_time: float = 0.0,
):
    """
    Creates a sin wave trajectory

    Args:
    - x_distance: length of sine wave along the x-axis
    - desired_velocity: desired velocity of trajectory in m/s
    - amplitude: amplitude of sine wave in meters
    - angular_freq: angular frequency of the sine wave in rad/m
    - start_position: start position of the path as a numpy column vector [x,y]^T
    - timestep: timestep of trajectory in seconds
    - start_time: when the trajectory starts
    """
    # Create Trajectory object
    trajectory = Trajectory()

    current_time = 0.0
    current_distance = 0.0
    total_path_length = compute_sin_arc_len(
        theta=x_distance, amplitude=amplitude, angular_freq=angular_freq
    )

    while current_distance < total_path_length:
        # Compute how far we have traveled
        current_distance = desired_velocity * (current_time - start_time)
        # Compute where we are along x-axis
        current_x = inverse_sin_arc_len(
            arclen=current_distance,
            amplitude=amplitude,
            angular_freq=angular_freq,
        )
        # Create trajectory point and add it to the trajectory object
        current_position = np.array(
            [[current_x], [amplitude * np.sin(angular_freq * current_x)]]
        )
        new_point = TrajectoryPoint(time=current_time, position=current_position)
        trajectory.add_point(point=new_point)

        # Increment time
        current_time += timestep

    # After everything is said and done, add start_position to every point
    points = trajectory.get_points()

    for point in points:
        point_position = point.get_position()
        new_position = point_position + start_position
        point.set_position(position=new_position)
