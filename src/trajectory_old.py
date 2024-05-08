"""Old definition of Trajectory object and related functions using OOP"""

import numpy as np
import numpy.typing as npt
from scipy.special import ellipeinc


class TrajectoryDerivative:
    """Definition of the derivative of a single 2D trajectory point."""

    def __init__(
        self,
        value: npt.NDArray[np.float64],
        derivative_number: int,
    ) -> None:
        """Populate data struct with x value, y value, and derivative number.

        Args:
        - value: value of the derivative as a numpy column vector [x_value, y_value]^T
        - derivative_number: a value of n means this struct represents nth derivative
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
        """Return the derivative number"""
        return self._derivative_number

    def get_value(self) -> npt.NDArray[np.float64]:
        """Return the value of the derivative"""
        return self._value


class TrajectoryPoint:
    """Definition of a single 2D trajectory point and its derivatives"""

    def __init__(
        self,
        time: float,
        position: npt.NDArray[np.float64],
        derivatives: list[TrajectoryDerivative] = None,
    ) -> None:
        """Initialize trajectory point with time, position, and derivatives of the position

        Args:
        - time: the time (seconds) at which the robot should be at the point
        - position: position of the point as a numpy column vector [x, y]^T
        - derivatives: the derivatives of the position as a list of TrajectoryDerivative objects
        """
        self.set_time(time=time)
        self.set_position(position=position)
        self.set_derivatives(derivatives=derivatives)

    def get_time(self) -> float:
        """Return the time."""
        return self._time

    def set_time(self, time: float) -> None:
        """Set the time of the point

        Args:
        - time: the time (seconds) at which the robot should be at the point
        """
        # Reject negative time values
        if time < 0:
            print("Error: negative time. Making positive.")
        else:
            self._time = time

    def get_position(self) -> npt.NDArray[np.float64]:
        """Return the position as numpy column vector [x, y]^T"""
        return self._position

    def set_position(self, position: npt.NDArray[np.float64]) -> None:
        """Set the position of the point

        Args:
        - position: numpy column vector [x,y]^T representing position to set
        """
        # Reject values with incorrect shape
        if np.shape(position) != (2, 1):
            print("Error: invalid shape")
            self._position = np.zeros(shape=(2, 1))
        else:
            self._position = position

    def get_derivative(self, nth_derivative: int = 1) -> npt.NDArray[np.float64]:
        """Return the nth derivative of the position.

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
        derivative: TrajectoryDerivative,
    ) -> None:
        """Add a derivative to this point.

        Args:
        - value: trajectory derivative object
        """
        self._derivatives.append(derivative)

    def set_derivatives(self, derivatives: list[TrajectoryDerivative]) -> None:
        """Set the derivatives of the position

        Args:
        - derivatives: the derivatives of the position as a list of TrajectoryDerivative objects
        """
        # If no derivatives are given, initialize an empty list
        if derivatives is None:
            self._derivatives: list[TrajectoryDerivative] = []
        else:
            self._derivatives = derivatives


class Trajectory:
    """Definition of a time-indexed 2D trajectory and its derivatives"""

    def __init__(self, points: list[TrajectoryPoint] = None):
        """Initialize empty trajectory"""
        if points is None:
            self._points: list[TrajectoryPoint] = []
        else:
            self._points: list[TrajectoryPoint] = points

    def add_point(self, point: TrajectoryPoint) -> None:
        """Add a point to the trajectory"""
        self._points.append(point)

    def get_position(self, time: float) -> npt.NDArray[np.float64]:
        """Return a position along the trajectory at a given time

        Args:
        - time: the time (seconds) of the position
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

        # If there are no pointselse:
        print("Error: no points in trajectory.")
        return np.zeros(shape=(2, 1))

    def get_derivative(
        self, time: float, derivative_number: int = 1
    ) -> npt.NDArray[np.float64]:
        """Return a derivative along the trajectory at a given time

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
        print("Error: no points in trajectory.")
        return np.zeros(shape=(2, 1))

    def get_points(self) -> list[TrajectoryPoint]:
        """Returns the list of trajectory points"""
        return self._points

    def _numerically_differentiate(
        self,
        curr_point: TrajectoryPoint,
        prev_point: TrajectoryPoint = None,
        next_point: TrajectoryPoint = None,
        derivative_number: int = 1,
    ) -> TrajectoryDerivative:
        """Numerically calculate the derivative at a trajectory point.

        Args:
        - curr_point: the point to calculate the derivative at
        - prev_point: a point at the time just before the current time
        - next_point: a point at the time just after the current time
        - derivative_number: which derivative is being taken (1 = 1st, 2 = 2nd)

        Returns:
        - The derivative at the point as a TrajectoryDerivative object
        """
        # Error handling
        if prev_point is None and next_point is None:
            print("Error: to calculate derivative, at least 2 points are needed.")

        # Get the current position and time
        if derivative_number == 1:
            curr_pos = curr_point.get_position()
        else:
            curr_pos = curr_point.get_derivative(derivative_number - 1)

        curr_time = curr_point.get_time()

        # If previous point is known, get previous position and time
        if prev_point is not None:
            if derivative_number == 1:
                prev_pos = prev_point.get_position()
            else:
                prev_pos = prev_point.get_derivative(derivative_number - 1)

            prev_time = prev_point.get_time()

            # Calculate previous derivative
            d_prev = (curr_pos - prev_pos) / (curr_time - prev_time)

        # If next point is known, get next position and time
        if next_point is not None:
            if derivative_number == 1:
                next_pos = next_point.get_position()
            else:
                next_pos = next_point.get_derivative(derivative_number - 1)

            next_time = next_point.get_time()

            # Calculate next derivative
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

        # Create derivative object using dx and dy
        derivative_obj = TrajectoryDerivative(
            value=derivative, derivative_number=derivative_number
        )
        return derivative_obj

    def calculate_derivatives(self, num_derivatives: float) -> None:
        """Calculates derivatives for every position point along the trajectory

        Args:
        - num_derivatives: number of derivatives to calculate
            - For example: 2 => calculates 1st and 2nd derivatives
        """
        for derivative_number in range(1, num_derivatives + 1):
            idx: int = 0
            last_idx: int = len(self._points) - 1
            while idx <= last_idx:
                curr_point = self._points[idx]
                # For the first point, there is no previous point
                if idx == 0:
                    prev_point = None
                    next_point = self._points[idx + 1]
                # For the last point, there is no next point
                elif idx == last_idx:
                    next_point = None
                    prev_point = self._points[idx - 1]
                # For the rest of the points, the next and previous points are known
                else:
                    next_point = self._points[idx + 1]
                    prev_point = self._points[idx - 1]

                derivative: TrajectoryDerivative = self._numerically_differentiate(
                    curr_point=curr_point,
                    next_point=next_point,
                    prev_point=prev_point,
                    derivative_number=derivative_number,
                )

                # Add the derivative to the point
                self._points[idx].add_derivative(derivative=derivative)

                # Increment index
                idx += 1

    # DEBUG FUNCTIONS-----------------------------------------------------------------------------

    def print_points(self) -> None:
        """Prints all the points"""
        for point in self._points:
            pos = point.get_position()
            print("x: " + str(pos.item(0)) + ", y: " + str(pos.item(1)))

    def print_derivatives(self, derivative_number: int = 1) -> None:
        """Prints all the derivatives and their magnitudes"""
        for point in self._points:
            der = point.get_derivative(nth_derivative=derivative_number)
            print("x: " + str(der.item(0)) + ", y: " + str(der.item(1)))
            print("Abs: " + str(np.linalg.norm(der)))

    def print_times(self) -> None:
        """Prints all the time values"""
        for point in self._points:
            print("t: " + str(point.get_time()))


# CREATE_SIN_TRAJECTORY AND RELATED FUNCTIONS ----------------------------------------------------


def compute_sin_arc_len(
    theta: float, amplitude: float = 1.0, angular_freq: float = 1.0
):
    """Compute the arc length of a sine wave from 0 to theta

    Args:
    - theta: input to the sine wave function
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
    """Given arc length of a sine wave from 0 to theta, compute theta

    COMPUTATIONALLY DEMANDING!

    Args:
    - arclen: arc length used to solve for theta
    - amplitude: amplitude of sine wave
    - angular_freq: angular frequency of sine wave
    - accuracy: theta will be accurate to this number of decimal places

    Returns:
    - theta: the input to the sine wave that produces the given arc length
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
    - arclen: given arc length of a sine wave from 0 to theta, this function computes theta
    - start_theta: theta starts from here and increments until the correct arc length is achieved
    - amplitude: amplitude of sine wave
    - angular_freq: angular frequency of sine wave
    - accuracy: theta will be accurate to this number of decimal places

    Returns:
    - theta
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


def create_sin_trajectory(
    x_distance: float,
    desired_velocity: float = 1.0,
    amplitude: float = 1.0,
    angular_freq: float = 1.0,
    start_position: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
    timestep: float = 0.01,
    start_time: float = 0.0,
) -> Trajectory:
    """Creates a sin wave trajectory (position and time at each point, no derivatives)

    Args:
    - x_distance: length of sine wave along the x-axis
    - desired_velocity: desired velocity of trajectory in m/s
    - amplitude: amplitude of sine wave in meters
    - angular_freq: angular frequency of the sine wave in rad/m
    - start_position: start position of the path as a numpy column vector [x,y]^T
    - timestep: timestep of trajectory in seconds
    - start_time: when the trajectory starts in seconds

    Returns:
    - Sin wave trajectory containe in a Trajectory object
    """
    # Error handling
    if timestep < 0.0:
        print("Invalid timestep. Cannot be negative. Making positive")
        timestep *= -1

    if np.shape(start_position) != (2, 1):
        print("Invalid shape for start_position. Modifying to correct shape")
        start_position = np.array([[start_position.item(0)], [start_position.item(1)]])

    if desired_velocity < 0.0:
        print("Error: negative desired velocity. Making positive")
        desired_velocity *= -1

    # Initialize variables
    points: list[TrajectoryPoint] = []
    current_time = 0.0
    current_distance = 0.0
    total_path_length = compute_sin_arc_len(
        theta=x_distance, amplitude=amplitude, angular_freq=angular_freq
    )
    previous_x = 0.0

    # Create the trajectory point-by-point
    while current_distance < total_path_length:
        # Compute how far we have traveled
        current_distance = desired_velocity * (current_time - start_time)

        # Compute where we are along x-axis
        current_x = inverse_sin_arc_len_fast(
            arclen=current_distance,
            amplitude=amplitude,
            angular_freq=angular_freq,
            start_theta=previous_x,
        )
        previous_x = current_x

        # Compute our current x,y position
        current_position = np.array(
            [[current_x], [amplitude * np.sin(angular_freq * current_x)]]
        )

        # Create trajectory point with x,y position and add it to a list
        new_point = TrajectoryPoint(time=current_time, position=current_position)
        points.append(new_point)

        # Increment time
        current_time += timestep

    # Add start_position to every point to shift the whole sine wave
    #   so the start of the sine wave coincides with start_position
    for point in points:
        point_position = point.get_position()
        new_position = point_position + start_position
        point.set_position(position=new_position)

    trajectory = Trajectory(points=points)
    return trajectory


# END OF CREATE_SIN_TRAJECTORY AND RELATED FUNCTIONS ---------------------------------------------


def compute_spatial_index(
    current_time: float,
    path_length: float = 1.0,
    velocity_desired: float = 1.0,
    start_time: float = 0.0,
) -> float:
    """Given current time, output spatial index along the path.

    Args:
    - current_time: current time
    - path_length: total length of the path in meters
    - velocity_desired: desired velocity in m/s
    - start_time: start time in s

    Returns:
    - Spatial index
        - (distance from start to current location) / (total path length)
    """
    return (velocity_desired * (current_time - start_time)) / path_length
