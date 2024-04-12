"""Definition of data structs for robot state and robot derivatives"""

import numpy as np
import numpy.typing as npt


class RobotState:
    """Data struct for robot state."""

    def __init__(self, state: npt.NDArray[np.float64] = np.zeros((3, 1))) -> None:
        """Initialize robot state data.

        Args:
        - state: numpy column vector of the form [x, y, theta]^T
        """
        self.x = state.item(0)
        self.y = state.item(1)
        self.theta = state.item(2)

    def position_vector(self) -> npt.NDArray[np.float64]:
        """Return a column vector containing only x and y coordinates.

        Args:
        - None

        Returns:
        - Numpy array of the form [x, y]^T
        """
        return np.array([[self.x], [self.y]])

    def to_vector(self) -> npt.NDArray[np.float64]:
        """Return a column vector with robot state data.

        Args:
        - None

        Returns:
        - Numpy array of the form [x, y, theta]^T
        """
        return np.array([[self.x], [self.y], [self.theta]])

    def set_state(self, state: npt.NDArray[np.float64] = np.zeros((3, 1))) -> None:
        """Populate struct data with data from numpy array.

        Args:
        - state: numpy array of the form [x, y, theta]^T

        Returns:
        - Nothing
        """
        self.x = state.item(0)
        self.y = state.item(1)
        self.theta = state.item(2)


class RobotDerivatives:
    """Data struct for derivative of robot state."""

    def __init__(self, derivatives: npt.NDArray[np.float64] = np.zeros((3, 1))) -> None:
        """Initialize robot derivatives.

        Args:
        - derivatives: numpy column vector of the form
            [x_dot, y_dot, theta_dot]^T
        """
        self.x_dot = derivatives.item(0)
        self.y_dot = derivatives.item(1)
        self.theta_dot = derivatives.item(2)

    def to_vector(self) -> npt.NDArray[np.float64]:
        """Return a column vector containing robot state derivatives.

        Args:
        - None

        Returns:
        - Numpy array of the form [x_dot, y_dot, theta_dot]^T
        """
        return np.array([[self.x_dot], [self.y_dot], [self.theta_dot]])

    def set_values(
        self, derivatives: npt.NDArray[np.float64] = np.zeros((3, 1))
    ) -> None:
        """Populate struct data with data from numpy array.

        Args:
        - state: numpy array [x_dot, y_dot, theta_dot]^T

        Returns:
        - Nothing
        """
        self.x_dot = derivatives.item(0)
        self.y_dot = derivatives.item(1)
        self.theta_dot = derivatives.item(2)
