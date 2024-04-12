"""Definition of data struct for sim params. Also contains default param values."""

from enum import Enum

from trajectory import Trajectory
from robot_state import RobotState, RobotDerivatives


class CntrlType(Enum):
    """Enum for trajectory controller type"""

    INPUT_OUTPUT = 1
    DYNAMIC_FEEDBACK = 2


class TrajectoryCntrlParams:
    """Parameters for trajectory follow controller"""

    def __init__(
        self, control_method, proportional_gain, derivative_gain, point_distance
    ) -> None:
        """Initialize struct with given parameters"""
        self.control_method: CntrlType = control_method
        self.prop_gain: float = proportional_gain
        self.derivative_gain: float = derivative_gain
        self.point_distance: float = point_distance


class SimParams:
    """Definition of data struct for sim params."""

    def __init__(
        self,
        max_velocity: float,
        bot_start_pos: RobotState,
        bot_start_deriv: RobotDerivatives,
        cntrl_params: TrajectoryCntrlParams,
        trajectory: Trajectory,
    ) -> None:
        """Initialize struct with given parameters"""
        self.max_velocity = max_velocity
        self.bot_start_pos = bot_start_pos
        self.bot_start_deriv = bot_start_deriv
        self.cntrl_params = cntrl_params
        self.trajectory = trajectory
