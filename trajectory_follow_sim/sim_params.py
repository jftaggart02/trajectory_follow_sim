"""Definition of data struct for sim params."""

from enum import Enum
from dataclasses import dataclass

import numpy as np

from trajectory_follow_sim.trajectory import Trajectory


class CntrlType(Enum):
    """Enum for trajectory controller type"""

    INPUT_OUTPUT = 1
    DYNAMIC_FEEDBACK = 2
    INPUT_OUTPUT_ZERO_ERROR = 3


@dataclass
class TrajectoryCntrlParams:
    """Data struct for trajectory follow controller parameters

    Attributes:
        max_velocity: max velocity of robot
        control_method: 1 = input/output, 2 = dynamic feedback, 3 = input/output zero error
        prop_gain: proportional gain for controller
        derivative_gain: derivative gain for controller
        point_distance: distance to point in front of robot for input/output control
    """

    max_velocity: float
    control_method: CntrlType
    prop_gain: float
    derivative_gain: float
    point_distance: float


@dataclass
class SimParams:
    """Data struct for sim params.

    Attributes:
        initial_state: initial state of robot as numpy column vector [x, y, theta]^T
        initial_deriv: initial derivatives of robot as numpy column vector (d/dt)[x, y, theta]^T
        cntrl_params: parameters for the robot controller
        trajectory: trajectory for robot to follow
        timestep: timestep of simulation
        duration: duration of simulation
    """

    initial_state: np.ndarray
    initial_deriv: np.ndarray
    cntrl_params: TrajectoryCntrlParams
    trajectory: Trajectory
    timestep: float
    duration: float


@dataclass
class PlotParams:
    """Data struct for plotting parameters

    Attributes:
        auto_scale: if True, graph scale is set automatically set
        padding: if auto_scale is True, amount of empty space around the edges of the graph
        (percent of total graph width)
        x_scale: max and min x values of the graph (meters). Ignored if auto_scale is True
        y_scale: max and min y values of the graph (meters). Ignored if auto_scale is True
        refresh_rate: graph refresh rate (Hz) (for animation only)
        robot_arrow_length: length of robot arrow (meters) (for animation only)
    """

    auto_scale: bool = True
    padding: float = 10.0
    x_scale: tuple[float, float] = (-10.0, 10.0)
    y_scale: tuple[float, float] = (-10.0, 10.0)
    refresh_rate: float = 10.0
    robot_arrow_length: float = 0.7
