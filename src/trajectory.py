"""Definition of Trajectory object and related functions"""

from collections.abc import Callable
import numpy as np
import numpy.typing as npt

class TrajectoryPoint():
    """Definition of 2D trajectory point and its derivatives."""
    def __init__(self, num_derivatives: int = 2):
        """
        Initialize empty trajectory point.
        
        Args:
        - Num_derivatives: number of derivatives slots to create initially
        """
        # Reject negative numbers for num_derivatives
        if num_derivatives < 0:
            error_msg = "Error in TrajectoryPoint.__init__(): negative value for"
            + " num_derivatiives. Setting num_derivatives to 0."
            print(error_msg)
            self.num_derivatives = 0
        else:
            self.num_derivatives = num_derivatives

        # Create array to store position and derivatives
        self._data: list[npt.NDArray[np.float64]]

        # Create slot in array for the position
        self._data.append(np.zeros(shape=(2, 1)))

        # Add slots for each derivative
        for _ in range(0, self.num_derivatives):
            self._data.append(np.zeros(shape=(2, 1)))

    def get_data(self, nth_derivative: int = 0):
        """
        If nth_derivative is 0, return the position. Otherwise, return the nth derivative of the 
        position.

        Args:
        - nth_derivative: 0 means return position, n means return nth derivative
        """
        # Reject invalid values for nth_derivative
        error_msg = "Error in TrajectoryPoint.get_data(): invalid value for nth_derivatives. "
        + "Setting nth_derivative to: "
        if nth_derivative > self.num_derivatives:
            error_msg += str(self.num_derivatives)
            print(error_msg)
            nth_derivative = self.num_derivatives
        elif nth_derivative < 0:
            error_msg += str(0)
            print(error_msg)
            nth_derivative = 0

        return self._data[nth_derivative]
    
    def set_data(
            self,
            data: npt.NDArray[np.float64] = np.zeros(shape=(2,1)),
            nth_derivative: int = 0
        ):
        """
        If nth_derivative is 0, set position data. Else, set nth_derivative data.

        Args:
        - data: [x, y]^T
        - nth_derivative: 0 means set position to "data", n means set nth derivative to "data"
        """
        # Reject invalid values for nth_derivative
        error_msg = "Error in TrajectoryPoint.get_data(): invalid value for nth_derivatives. "
        + "Setting nth_derivative to: "
        if nth_derivative > self.num_derivatives:
            error_msg += str(self.num_derivatives)
            print(error_msg)
            nth_derivative = self.num_derivatives
        elif nth_derivative < 0:
            error_msg += str(0)
            print(error_msg)
            nth_derivative = 0
        
        self._data[nth_derivative] = data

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
        

def create_trajectory(
    function: Callable[[float], npt.NDArray[np.float64]],
    timestep: float,
    v_d: float,
    num_derivatives: int
) -> Trajectory:
    """
    Create a time-indexed trajectory with specified number of derivatives.

    Args:
    - function: given a spatial index from 0.0 to 1.0, returns a 2D point [x, y]^T 
    - timestep: timestep of trajectory to be created
    - v_d: desired velocity of trajectory to be created
    - num_derivatives: number of derivatives to be calculated
    """
