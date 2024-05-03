"""
Trajectory:

"""

from dataclasses import dataclass
import numpy as np

@dataclass
class Trajectory:
    """Definition of trajectory"""
    positions: list[np.ndarray]
    derivs: dict[int, np.ndarray]


def numerically_differentiate(
    curr_point: np.ndarray,
    prev_point: np.ndarray = None,
    next_point: np.ndarray = None,
) -> np.ndarray:
    """Numerically calculate the derivative at a trajectory point.

    Args:
    - curr_point: the point to calculate the derivative at
    - prev_point: a point at the time just before the current time
    - next_point: a point at the time just after the current time
    - derivative_number: which derivative is being taken (1 = 1st, 2 = 2nd)

    Returns:
    - The derivative at the point
    """
    # Error handling
    if prev_point is None and next_point is None:
        print("Error: to calculate derivative, at least 2 points are needed.")

    # If previous point is known, calculate previous derivative
    if prev_point is not None:
        curr_pos = np.array([[curr_point.item(0)],[curr_point.item(1)]])
        prev_pos = np.array([[prev_point.item(0)],[prev_point.item(1)]])
        curr_time = curr_point.item(2)
        prev_time = prev_point.item(2)

        d_prev = (curr_pos - prev_pos) / (curr_time - prev_time)

    # If next point is known, calculate next derivative
    if next_point is not None:
        curr_pos = np.array([[curr_point.item(0)],[curr_point.item(1)]])
        next_pos = np.array([[next_point.item(0)],[next_point.item(1)]])
        curr_time = curr_point.item(2)
        next_time = next_point.item(2)

        d_next = (next_pos - curr_pos) / (next_time - curr_time)

    # If both are known, calculate average derivative
    if prev_point is not None and next_point is not None:
        d_avg = (d_prev + d_next) / 2

    # Set dx and dy according to which points are known
    if prev_point is None:
        derivative = d_next
    elif next_point is None:
        derivative = d_prev
    else:
        derivative = d_avg

    # Return the derivative
    return derivative