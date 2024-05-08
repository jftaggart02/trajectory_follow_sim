"""Definition of data struct for sim params. Also contains default param values."""

from enum import Enum
from dataclasses import dataclass

import numpy as np

from src.trajectory_old import Trajectory


class CntrlType(Enum):
    """Enum for trajectory controller type"""

    INPUT_OUTPUT = 1
    DYNAMIC_FEEDBACK = 2


@dataclass
class TrajectoryCntrlParams:
    """Data struct for trajectory follow controller parameters

    Attributes:
        control_method: 1 for input/output control, 2 for dynamic feedback control
        prop_gain: proportional gain for controller
        derivative_gain: derivative gain for controller
        point_distance: distance to point in front of robot for input/output control
    """

    control_method: CntrlType
    prop_gain: float
    derivative_gain: float
    point_distance: float


@dataclass
class SimParams:
    """Data struct for sim params.

    Attributes:
        max_velocity: max velocity of robot
        initial_state: initial state of robot as numpy column vector [x, y, theta]^T
        initial_deriv: initial derivatives of robot as numpy column vector (d/dt)[x, y, theta]^T
        cntrl_params: parameters for the robot controller
        trajectory: trajectory for robot to follow
        timestep: timestep of simulation
    """

    max_velocity: float
    initial_state: np.ndarray
    initial_deriv: np.ndarray
    cntrl_params: TrajectoryCntrlParams
    trajectory: Trajectory
    timestep: float
