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
        # Error handling for position shape!
        # Reject values with incorrect shape
        if np.shape(position) != (2, 1):
            print("Error: invalid shape")
            self._position = np.zeros(shape=(2, 1))
        else:
            self._position = position

        self._derivatives = derivatives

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
    """Definition of a time-indexed 2D trajectory and its derivatives."""
    def __init__(self):
        """Initialize empty trajectory."""
        _points: list[TrajectoryPoint]

    def add_point(
        self,
        nth_derivative: int = 0, 
        time: float = 0.0,
        data: npt.NDArray[np.float64] = np.zeros(shape=(2, 1))
    ):
        """Add a point or its nth derivative."""
        