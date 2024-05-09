"""Example of trajectory follow sim working"""

import numpy as np

from trajectory_follow_sim.sim import simulate_and_animate, auto_graph_scale
from trajectory_follow_sim.trajectory import SinWaveParams, create_sin_trajectory
from trajectory_follow_sim.sim_params import TrajectoryCntrlParams, SimParams, CntrlType, PlotParams


def sim_example():
    """As an example, set up parameters and run the sim."""
    # Define sin wave params for trajectory
    sin_params = SinWaveParams(
        amplitude=2.0,
        x_distance=15.0,
        angular_freq=1.0,
        start_position=np.array([[3.0], [3.0]]),
    )
    # Create sin trajectory
    sin_trajectory = create_sin_trajectory(
        sin_params=sin_params, desired_velocity=2.0, num_derivatives=2
    )

    # Define controller parameters
    cntrl_params = TrajectoryCntrlParams(
        max_velocity=10.0,
        control_method=CntrlType.DYNAMIC_FEEDBACK,
        prop_gain=2.0,
        derivative_gain=2.0,
        point_distance=1.0,
    )

    # Define simulation parameters
    sim_params = SimParams(
        initial_state=np.array([[0.0], [0.0], [0.0]]),
        initial_deriv=np.array([[0.0], [0.0], [0.0]]),
        cntrl_params=cntrl_params,
        trajectory=sin_trajectory,
        timestep=0.01,
        duration=60.0,
    )

    # Define plotting parameters for animation
    x_scale, y_scale = auto_graph_scale(
        trajectory=sin_trajectory, initial_state=sim_params.initial_state, padding=10.0
    )
    plot_params = PlotParams(x_scale=x_scale, y_scale=y_scale, refresh_rate=10.0)

    # Run simulation and plot results
    simulate_and_animate(sim_params=sim_params, plot_params=plot_params)


if __name__ == "__main__":
    sim_example()
