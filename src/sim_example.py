"""Example of trajectory follow sim working"""

import numpy as np

import trajectory_follow_sim
import trajectory
import sim_params


# Define sin wave params for trajectory
sin_params = trajectory.SinWaveParams(
    amplitude=3.0,
    x_distance=10.0,
    angular_freq=0.7,
    start_position=np.array([[0.0], [0.0]]),
)
# Create sin trajectory
sin_trajectory = trajectory.create_sin_trajectory(
    sin_params=sin_params, desired_velocity=2.0, num_derivatives=2
)

# Define controller parameters
cntrl_params = sim_params.TrajectoryCntrlParams(
    max_velocity=3.0,
    control_method=sim_params.CntrlType.INPUT_OUTPUT_ZERO_ERROR,
    prop_gain=1.0,
    derivative_gain=1.2,
    point_distance=1.0,
)

# Define simulation parameters
params = sim_params.SimParams(
    initial_state=np.array([[2.0], [-2.0], [0.0]]),
    initial_deriv=np.array([[0.0], [0.0], [0.0]]),
    cntrl_params=cntrl_params,
    trajectory=sin_trajectory,
    timestep=0.01,
    duration=60.0,
)

# Run simulation and plot results
trajectory_follow_sim.simulate_and_plot(sim_params=params)
