"""Definition of Trajectory object and related functions"""

import numpy as np
import numpy.typing as npt

class TrajectoryDerivative():
    """Definition of derivative of 2D trajectory point."""
    def __init__(
        self, 
        value: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
        derivative_number: int = 1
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

class TrajectoryPoint():
    """Definition of 2D trajectory point and its derivatives."""
    def __init__(
            self,
            time: float = 0.0,
            position: npt.NDArray[np.float64] = np.zeros(shape=(2, 1)),
            derivatives: list[TrajectoryDerivative] = []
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
            derivative_number: int = 1
        ) -> None:
        """
        Add a derivative to this point.

        Args:
        - value: numpy column vector [x_value, y_value]^T
        - derivative_number: n means this function adds the nth derivative
        """
        derivative = TrajectoryDerivative(
            value = value,
            derivative_number=derivative_number
        )
        self._derivatives.append(derivative)

class Trajectory():
    """Definition of a time-indexed 2D trajectory and its derivatives"""
    def __init__(self):
        """Initialize empty trajectory"""
        self._points: list[TrajectoryPoint] = []

    def add_point(
        self,
        point: TrajectoryPoint = TrajectoryPoint()
    ) -> None:
        """
        Add a point to the trajectory
        
        Args:
        - point: point to add to the trajectory
        """
        self._points.append(point)

    def get_position(
        self,
        time: float
    ) -> npt.NDArray[np.float64]:
        """
        Return a position along the trajectory at a given time

        Args:
        - time: the time of the position
        """
        if len(self._points) != 0:
            # Find point with the time value closest to given time
            min_diff = np.abs(time-self._points[0].get_time())
            closest_point = self._points[0]
            for point in self._points:
                diff = np.abs(time-point.get_time())
                if diff < min_diff:
                    min_diff = diff
                    closest_point = point

            return closest_point.get_position()
        
        # If there are no points
        else:
            print("Error: no points in trajectory.")
            return np.zeros(shape=(2, 1))

    def get_derivative(
        self,
        time: float,
        derivative_number: int = 1
    ) -> npt.NDArray[np.float64]:
        """
        Return a derivative along the trajectory at a given time
        
        Args:
        - time: the time of the derivative
        - derivative_number: a value of n corresponds to nth derivative
        """
        if len(self._points) != 0:
            # Find point with the time value closest to given time
            min_diff = np.abs(time-self._points[0].get_time())
            closest_point = self._points[0]
            for point in self._points:
                diff = np.abs(time-point.get_time())
                if diff < min_diff:
                    min_diff = diff
                    closest_point = point

            return closest_point.get_derivative(nth_derivative=derivative_number)
        
        # If there are no points in trajectory
        else:
            print("Error: no points in trajectory.")
            return np.zeros(shape=(2, 1))

def create_sin_trajectory():
    """"""