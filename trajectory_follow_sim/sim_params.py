"""Definition of data struct for sim params."""

from enum import Enum
from dataclasses import dataclass

import numpy as np

from trajectory_follow_sim.trajectory import Trajectory


class CntrlType(Enum):
    """Enum for trajectory controller type.

    Attributes:
        INPUT_OUTPUT(int): represents input/output controller type
        DYNAMIC_FEEDBACK(int): represents dynamic feedback controller type
        INPUT_OUTPUT_ZERO_ERROR(int): represents input/output zero error controller type
    """

    INPUT_OUTPUT = 1
    DYNAMIC_FEEDBACK = 2
    INPUT_OUTPUT_ZERO_ERROR = 3


@dataclass
class TrajectoryCntrlParams:
    """Data struct for trajectory follow controller parameters.

    Attributes:
        max_velocity(float): max velocity of robot (m/s)
        control_method(CntrlType): 1=input/output, 2=dynamic feedback, 3=input/output zero error
        prop_gain(float): proportional gain for controller
        derivative_gain(float): derivative gain for controller
        point_distance(float): distance (m) to point in front of robot for input/output control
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
        initial_state(ndarray): initial state of robot [x, y, theta]^T
        initial_deriv (ndarray): initial derivatives of robot (d/dt)[x, y, theta]^T
        cntrl_params(TrajectoryCntrlParams): parameters for the robot controller
        trajectory(Trajectory): trajectory for robot to follow
        timestep(float): timestep of simulation (s)
        duration(float): duration of simulation (s)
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
        auto_scale(bool): if True, graph scale is set automatically set
        padding(float): if auto_scale is True, amount of empty space around the edges of the graph
        (percent of total graph width)
        x_scale(tuple[float, float]): (min, max) x limits of the graph (meters). Ignored if
        auto_scale is True
        y_scale(tuple[float, float]): (min, max) y limits of the graph (meters). Ignored if
        auto_scale is True
        refresh_rate(float): graph refresh rate (Hz). For animation only
        robot_arrow_length(float): length of robot arrow (meters). For animation only
    """

    auto_scale: bool = True
    padding: float = 10.0
    x_scale: tuple[float, float] = (-10.0, 10.0)
    y_scale: tuple[float, float] = (-10.0, 10.0)
    refresh_rate: float = 10.0
    robot_arrow_length: float = 0.7
