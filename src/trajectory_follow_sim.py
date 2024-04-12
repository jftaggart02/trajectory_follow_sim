"""Simulates a robot following a defined trajectory"""

from robot_state import RobotState, RobotDerivatives
from sim_params import SimParams


class TrajectoryFollowSim:
    """Simulates a robot following a defined trajectory

    Assumes the robot is a simple unicycle model (inputs are velocity and angular velocity, and
    the robot can move only forward or backward)
    """

    def __init__(self, params: SimParams) -> None:
        """Initializes sim with given parameters"""
        # Set parameters
        self.set_parameters(params=params)

        # Initialize variables
        self.state = self.params.bot_start_pos
        self.derivatives = self.params.bot_start_deriv

    def set_parameters(self, params: SimParams) -> None:
        """Sets sim parameters"""
        self.params = params

    def input_output_cntrl(self) -> tuple[float, float]:
        """Given vehicle state and trajectory information, return velocity commands using
        input/output control.

        Args:
            None

        Returns:
            (vd, wd): desired velocity and angular velocity
        """
        print("Implement")

    def dynamic_feedback_cntrl(self) -> tuple[float, float]:
        """Given vehicle state and trajectory information, return velocity commands using
        dynamic feedback control.

        Args:
            None

        Returns:
            (vd, wd): desired velocity and angular velocity
        """
        print("Implement")
