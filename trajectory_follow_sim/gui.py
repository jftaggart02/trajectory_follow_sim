"""Runs a GUI for the Trajectory Simulator."""

import tkinter as tk

import numpy as np

from trajectory_follow_sim.sim import simulate_and_animate
from trajectory_follow_sim.trajectory import SinWaveParams, create_sin_trajectory
from trajectory_follow_sim.sim_params import (
    TrajectoryCntrlParams,
    SimParams,
    CntrlType,
    PlotParams,
)


TITLE_FONT = ("Helvetica", 12, "bold")


def create_entry_column(
    master: tk.Tk,
    label_list: list[str],
    entry_width: int,
    default_values: list[float],
) -> tuple[tk.Frame, list[tk.Entry]]:
    """Create a column of labelled entries.

    Args:
        master(tkinter.Tk): the master frame or window
        label_list(list[str]): a list of strings for the label text
        entry_width(int): width (characters) of entries
        default_values(list[float]): default values for entries

    Returns:
        tuple[tkinter.Frame, list[tkinter.Label]]: (created frame, list of entry objects)
    """
    # Create the frame in which the labels will live
    frame = tk.Frame(master=master)

    entry_list = []

    index = 0
    for label_text in label_list:
        # Create the label
        tk_label = tk.Label(master=frame, text=label_text)

        # Create the entry
        entry = tk.Entry(master=frame, width=entry_width)
        entry.insert(0, default_values[index])

        # Place the label and the entry on the same row within the frame
        tk_label.grid(row=index, column=0, sticky="w")
        entry.grid(row=index, column=1, sticky="w")

        # Add the entry to the list
        entry_list.append(entry)
        index += 1

    return (frame, entry_list)


def create_entry_column_with_title(
    master: tk.Tk,
    entry_width: int,
    entry_labels: list[str],
    entry_defaults: list[any],
    title: str,
) -> tuple[tk.Frame, list[tk.Entry]]:
    """Create a column of labelled entries with a title at the top.

    Args:
        master(tkinter.Tk): master frame or window
        entry_width(int): width of each entry
        entry_labels(tkinter.Label): labels to go next to each entry
        entry_defaults(list[any]): default values for each entry

    Returns:
        tuple[tk.Frame, list[tk.Entry]]: (frame in which the elements reside, list of entry objects)
    """
    outer_frame = tk.Frame(master=master)

    #   Title for the entry column
    entry_column_title = tk.Label(master=outer_frame, text=title, font=TITLE_FONT)

    #   Create a column of entries
    (entry_frame, entry_objects) = create_entry_column(
        master=outer_frame,
        label_list=entry_labels,
        entry_width=entry_width,
        default_values=entry_defaults,
    )

    #   Organize the elements
    entry_column_title.grid(row=0, column=0, sticky="w")
    entry_frame.grid(row=1, column=0, sticky="w")

    return (outer_frame, entry_objects)


def get_entry_values(entry_list: list[tk.Entry]) -> list[float]:
    """Get the float values of the entry objects in the list.

    Args:
        entry_list(list[tkinter.Entry]): a list of entry objects

    Returns:
        list[float]: the float values of the entry objects in a list
    """
    value_list: list[float] = []
    for entry in entry_list:
        value_list.append(float(entry.get()))

    return value_list


def run_sim_from_gui(  # pylint:disable=too-many-arguments, too-many-locals
    sine_param_entries: list[tk.Entry],
    cntrl_param_entries: list[tk.Entry],
    sim_param_entries: list[tk.Entry],
    plot_param_entries: list[tk.Entry],
    auto_graph_scale: tk.StringVar,
    cntrl_method: tk.StringVar,
):
    """Using the input from the GUI, set up parameters and run the simulation.

    Args:
        sine_param_entries(list[tkinter.Entry]): list of entry wigets for sine trajectory
        parameters
        cntrl_param_entries(list[tkinter.Entry]): list of entry widgets for controller parameters
        sim_param_entries(list[tkinter.Entry]): list of entry widgets for sim parameters
        plot_param_entries(list[tkinter.Entry]): list of entry widgets for plotting parameters
        auto_graph_scale(tkinter.StringVar): string variable tied to the auto scale checkbox
        cntrl_method(tkinter.StringVar): string variable tied to the control type radio buttons

    Returns:
        Nothing
    """
    sine_param_values = get_entry_values(sine_param_entries)
    cntrl_param_values = get_entry_values(cntrl_param_entries)
    sim_param_values = get_entry_values(sim_param_entries)
    plot_param_values = get_entry_values(plot_param_entries)

    # Load struct with sine params
    sin_params = SinWaveParams(
        amplitude=sine_param_values[0],
        x_distance=sine_param_values[1],
        angular_freq=sine_param_values[2],
        start_position=np.array([[sine_param_values[3]], [sine_param_values[4]]]),
    )
    # Create sine trajectory
    sin_trajectory = create_sin_trajectory(
        sin_params=sin_params,
        desired_velocity=sine_param_values[5],
        num_derivatives=2,
        timestep=sine_param_values[6],
    )

    # Define controller parameters
    if cntrl_method.get() == "io":
        control_method = CntrlType.INPUT_OUTPUT
    elif cntrl_method.get() == "io_zero":
        control_method = CntrlType.INPUT_OUTPUT_ZERO_ERROR
    else:
        control_method = CntrlType.DYNAMIC_FEEDBACK
    cntrl_params = TrajectoryCntrlParams(
        max_velocity=cntrl_param_values[0],
        control_method=control_method,
        prop_gain=cntrl_param_values[1],
        derivative_gain=cntrl_param_values[2],
        point_distance=cntrl_param_values[3],
    )

    # Define simulation parameters
    sim_params = SimParams(
        initial_state=np.array(
            [[sim_param_values[0]], [sim_param_values[1]], [sim_param_values[2]]]
        ),
        initial_deriv=np.array([[0.0], [0.0], [0.0]]),
        cntrl_params=cntrl_params,
        trajectory=sin_trajectory,
        timestep=sim_param_values[3],
        duration=sim_param_values[4],
    )

    # Define plotting parameters for animation
    x_scale = (plot_param_values[2], plot_param_values[1])
    y_scale = (plot_param_values[4], plot_param_values[3])
    if auto_graph_scale.get() == "f":
        auto_scale = False
    else:
        auto_scale = True
    plot_params = PlotParams(
        auto_scale=auto_scale,
        padding=plot_param_values[0],
        x_scale=x_scale,
        y_scale=y_scale,
        refresh_rate=plot_param_values[5],
    )

    # Run simulation and animate results
    simulate_and_animate(sim_params=sim_params, plot_params=plot_params)


def create_sine_param_frame(
    entry_width: float, master: tk.Tk
) -> tuple[tk.Frame, list[tk.Entry]]:
    """Create the frame and elements within for the sine trajectory parameters.

    Args:
        entry_width(float): width of each entry widget
        master(tkinter.Tk): parent frame or window

    Returns:
        tuple[tk.Frame, list[tk.Entry]]: (sine param frame, list of entry widgets for parameters)
    """
    sine_param_title = "Sine Trajectory Parameters:"
    sin_params = {
        "Amplitude (m):": 2.0,
        "X Distance (m):": 15.0,
        "Angular Frequency (rad/s):": 1.0,
        "Start X Position (m):": 3.0,
        "Start Y Position (m):": 3.0,
        "Desired Velocity (m/s):": 2.0,
        "Trajectory Timestep (s):": 0.01,
    }
    (sine_param_frame, sine_param_entries) = create_entry_column_with_title(
        master=master,
        entry_width=entry_width,
        entry_labels=list(sin_params.keys()),
        entry_defaults=list(sin_params.values()),
        title=sine_param_title,
    )

    return (sine_param_frame, sine_param_entries)


def create_cntrl_param_frame(
    entry_width: float, master: tk.Tk
) -> tuple[tk.Frame, tk.StringVar, list[tk.Entry]]:
    """Create the frame and elements within for the controller parameters.

    Args:
        entry_width(float): width of each entry widget
        master(tkinter.Tk): parent frame or window

    Returns:
        tuple[tk.Frame, tk.StringVar, list[tk.Entry]]:
        (sine param frame, control type stringvar, list of entry widgets for parameters)
    """
    # Outer frame
    cntrl_param_frame = tk.Frame(master=master)

    # Create entry widgets for controller parameters
    cntrl_param_title = "Controller Parameters:"
    cntrl_params = {
        "Max Velocity (m/s):": 10.0,
        "Proportional Gain:": 2.0,
        "Derivative Gain:": 2.0,
        "Point Distance (m):": 1.0,
    }
    (cntrl_param_entry_frame, cntrl_param_entries) = create_entry_column_with_title(
        master=cntrl_param_frame,
        entry_width=entry_width,
        entry_labels=list(cntrl_params.keys()),
        entry_defaults=list(cntrl_params.values()),
        title=cntrl_param_title,
    )

    # Create a frame for the radio buttons and label
    cntrl_method_frame = tk.Frame(master=cntrl_param_frame)

    # Create a label for the radio buttons
    cntrl_method_label = tk.Label(master=cntrl_method_frame, text="Controller type:")

    # Create a set of radio buttons for controller type selection
    cntrl_method = tk.StringVar()
    io_cntrl = tk.Radiobutton(
        master=cntrl_method_frame,
        text="Input/Output",
        variable=cntrl_method,
        value="io",
    )
    io_cntrl_zero = tk.Radiobutton(
        master=cntrl_method_frame,
        text="I/O Zero Error",
        variable=cntrl_method,
        value="io_zero",
    )
    df_cntrl = tk.Radiobutton(
        master=cntrl_method_frame,
        text="Dynamic Feedback",
        variable=cntrl_method,
        value="df",
    )

    # Organize the radio buttons and label
    cntrl_method_label.grid(row=0, column=0, sticky="w")
    io_cntrl.grid(row=0, column=1, sticky="w")
    io_cntrl_zero.grid(row=1, column=1, sticky="w")
    df_cntrl.grid(row=2, column=1, sticky="w")

    # Organize the entry widgets and radio buttons within the outer frame
    cntrl_param_entry_frame.grid(row=0, column=0, sticky="w")
    cntrl_method_frame.grid(row=1, column=0, sticky="w")

    return (cntrl_param_frame, cntrl_method, cntrl_param_entries)


def create_sim_param_frame(
    entry_width: float, master: tk.Tk
) -> tuple[tk.Frame, list[tk.Entry]]:
    """Create the frame and elements within for the simulation parameters.

    Args:
        entry_width(float): width of each entry widget
        master(tkinter.Tk): parent frame or window

    Returns:
        tuple[tk.Frame, list[tk.Entry]]: (sim param frame, list of entry widgets for parameters)
    """
    sim_param_title = "Simulation Parameters:"
    sim_params = {
        "Initial X (m):": 0.0,
        "Initial Y (m):": 0.0,
        "Initial Theta (rad):": 0.0,
        "Timestep (s):": 0.01,
        "Duration (s):": 20.0,
    }
    (sim_param_frame, sim_param_entries) = create_entry_column_with_title(
        master=master,
        entry_width=entry_width,
        entry_labels=list(sim_params.keys()),
        entry_defaults=list(sim_params.values()),
        title=sim_param_title,
    )

    return (sim_param_frame, sim_param_entries)


def create_plot_param_frame(
    entry_width: float, master: tk.Tk
) -> tuple[tk.Frame, tk.StringVar, list[tk.Entry]]:
    """Create the frame and elements within for the plotting parameters.

    Args:
        entry_width(float): width of each entry widget
        master(tkinter.Tk): parent frame or window

    Returns:
        tuple[tk.Frame, tk.StringVar, list[tk.Entry]]:
        (plot param frame, auto scale stringvar, list of entry widgets for parameters)
    """
    # Outer frame
    plot_param_frame = tk.Frame(master=master)

    # Create entry widgets for parameters
    plot_param_title = "Plotting Parameters:"
    plot_params = {
        "Padding (percent):": 10.0,
        "X Max (m):": 10.0,
        "X Min (m):": -10.00,
        "Y Max (m):": 10.0,
        "Y Min (m):": -10.0,
        "Refresh Rate (Hz):": 10.0,
    }
    (plot_param_entry_frame, plot_param_entries) = create_entry_column_with_title(
        master=plot_param_frame,
        entry_width=entry_width,
        entry_labels=list(plot_params.keys()),
        entry_defaults=list(plot_params.values()),
        title=plot_param_title,
    )

    # Create checkbox for auto graph scale option
    auto_graph_scale = tk.StringVar()
    auto_scale_check = tk.Checkbutton(
        master=plot_param_frame,
        text="Auto Set Graph Scale",
        variable=auto_graph_scale,
        onvalue="t",
        offvalue="f",
    )

    # Organize the elements within the outer frame
    plot_param_entry_frame.grid(row=0, column=0, sticky="w")
    auto_scale_check.grid(row=1, column=0, sticky="w")

    return (plot_param_frame, auto_graph_scale, plot_param_entries)


def run_gui():
    """Runs a GUI for the Trajectory Follow Simulator.

    Args:
        None

    Returns:
        Nothing
    """

    # Set up the window
    window = tk.Tk()
    window.title("Trajectory Sim")

    # Constants
    entry_width = 10

    # Frame for sine trajectory parameters -------------------------------------------------------
    (sine_param_frame, sine_param_entries) = create_sine_param_frame(
        master=window,
        entry_width=entry_width,
    )

    # Frame for Controller Parameters ------------------------------------------------------------
    (cntrl_param_frame, cntrl_method, cntrl_param_entries) = create_cntrl_param_frame(
        master=window, entry_width=entry_width
    )

    # Frame for Sim Parameters ------------------------------------------------------------
    (sim_param_frame, sim_param_entries) = create_sim_param_frame(
        master=window,
        entry_width=entry_width,
    )

    # Frame for Plotting Parameters ------------------------------------------------------------
    (plot_param_frame, auto_graph_scale, plot_param_entries) = create_plot_param_frame(
        master=window,
        entry_width=entry_width,
    )

    # Organize the top-level frames
    sine_param_frame.grid(row=0, column=0, sticky="w", padx=10, pady=10)
    cntrl_param_frame.grid(row=1, column=0, sticky="w", padx=10, pady=10)
    sim_param_frame.grid(row=2, column=0, sticky="w", padx=10, pady=10)
    plot_param_frame.grid(row=3, column=0, sticky="w", padx=10, pady=10)
    btn_run_sim = tk.Button(master=window, text="Run sim!")
    btn_run_sim.grid(row=4, column=0, sticky="e", padx=10, pady=10)

    # Run the sim when the "Run sim!" button is pressed
    btn_run_sim.bind(
        sequence="<1>",
        func=lambda e: run_sim_from_gui(
            sine_param_entries=sine_param_entries,
            cntrl_param_entries=cntrl_param_entries,
            sim_param_entries=sim_param_entries,
            plot_param_entries=plot_param_entries,
            auto_graph_scale=auto_graph_scale,
            cntrl_method=cntrl_method,
        ),
    )

    # Run the application
    window.mainloop()


if __name__ == "__main__":
    run_gui()
