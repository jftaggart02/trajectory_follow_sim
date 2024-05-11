"""Runs a GUI for the Trajectory Simulator."""

import tkinter as tk


def create_entry_column(
    master: tk.Tk,
    label_list: list[str],
    entry_width: float,
    default_values: list[float],
) -> tuple[tk.Frame, list[tk.Entry]]:
    """Create a column of entries with labels.

    Args:
        master: the master frame/window
        label_list: a list of strings for the label text
        entry_width: width (characters) of entries
        default_values: default values for entries

    Returns:
        tuple[tk.Frame, list[tk.Label]]: (created frame, list of entry objects)
    """
    # Create the frame in which the labels will live
    frame = tk.Frame(master=master)

    entry_list = []

    # Create the labels and place them in the same column
    index = 0
    for label_text in label_list:
        # Create the label
        tk_label = tk.Label(master=frame, text=label_text)
        tk_label.grid(row=index, column=0, sticky="e")

        # Create the entry
        entry = tk.Entry(master=frame, width=entry_width)
        entry.insert(0, default_values[index])
        entry.grid(row=index, column=1, sticky="w")

        # Add the entry to the list
        entry_list.append(entry)
        index += 1

    return (frame, entry_list)


def make_gui():
    """Runs a GUI for the Trajectory Follow Simulator."""

    # Set up the window
    window = tk.Tk()
    window.title("Trajectory Sim")
    # window.resizable(width=False, height=False)

    # Constants
    float_entry_width = 10

    # Frame for sine trajectory parameters -------------------------------------------------------
    frm_sine_params = tk.Frame(master=window)

    #   Title for sine trajectory parameters
    sine_params_title = tk.Label(
        master=frm_sine_params, text="Sine Trajectory Parameters:"
    )

    #   Labelled entries for the parameters
    sin_param_labels = [
        "Amplitude (m):",
        "X Distance (m):",
        "Angular Frequency (rad/s):",
        "Start X Position (m):",
        "Start Y Position (m):",
        "Desired Velocity (m/s):",
    ]
    sin_param_defaults = [2.0, 15.0, 1.0, 3.0, 3.0, 2.0]
    (frm_sine_param_entries, sine_param_entries) = create_entry_column(
        master=frm_sine_params,
        label_list=sin_param_labels,
        entry_width=float_entry_width,
        default_values=sin_param_defaults,
    )

    #   Organize the sine trajectory parameter elements
    sine_params_title.grid(row=0, column=0, sticky="w")
    frm_sine_param_entries.grid(row=1, column=0, sticky="w")

    # Frame for Controller Parameters ------------------------------------------------------------
    frm_cntrl_params = tk.Frame(master=window)

    #   Title for Controller parameters
    cntrl_params_title = tk.Label(
        master=frm_cntrl_params, text="Controller Parameters:"
    )

    #   Button for controller type
    frm_cntrl_method = tk.Frame(master=frm_cntrl_params)
    cntrl_method_label = tk.Label(
        master=frm_cntrl_method, text="Controller type: Input/Output"
    )
    cntrl_method_label.grid(row=0, column=0)
    cntrl_method_btn = tk.Button(
        master=frm_cntrl_method,
        text="Cycle",
    )
    cntrl_method_btn.grid(row=0, column=1)

    #   Labelled entries for the parameters
    cntrl_params_labels = [
        "Max Velocity (m/s):",
        "Proportional Gain:",
        "Derivative Gain:",
        "Point Distance (m):",
    ]
    cntrl_params_defaults = [10.0, 2.0, 2.0, 1.0]
    (frm_cntrl_param_entries, cntrl_param_entries) = create_entry_column(
        master=frm_cntrl_params,
        label_list=cntrl_params_labels,
        entry_width=float_entry_width,
        default_values=cntrl_params_defaults,
    )

    #   Organize the control trajectory parameter elements
    cntrl_params_title.grid(row=0, column=0, sticky="w")
    frm_cntrl_param_entries.grid(row=1, column=0, sticky="w")
    frm_cntrl_method.grid(row=2, column=0, sticky="ew")

    # Frame for Sim Parameters ------------------------------------------------------------
    frm_sim_params = tk.Frame(master=window)

    #   Title for Controller parameters
    sim_params_title = tk.Label(master=frm_sim_params, text="Simulation Parameters:")

    #   Labelled entries for the parameters
    sim_params_labels = [
        "Initial X (m):",
        "Initial Y (m):",
        "Initial Theta (rad):",
        "Timestep (s):",
        "Duration (s):",
    ]
    sim_params_defaults = [0.0, 0.0, 0.0, 0.01, 60.0]
    (frm_sim_param_entries, sim_param_entries) = create_entry_column(
        master=frm_sim_params,
        label_list=sim_params_labels,
        entry_width=float_entry_width,
        default_values=sim_params_defaults,
    )

    #   Organize the control trajectory parameter elements
    sim_params_title.grid(row=0, column=0, sticky="w")
    frm_sim_param_entries.grid(row=1, column=0, sticky="w")

    # Frame for Plotting Parameters ------------------------------------------------------------
    frm_plot_params = tk.Frame(master=window)

    #   Title for Controller parameters
    plot_params_title = tk.Label(master=frm_plot_params, text="Plotting Parameters:")

    #   Labelled entries for the parameters
    plot_params_labels = [
        "Auto Scale (Y/N):",
        "Padding (percent):",
        "X Max (m):",
        "X Min (m):",
        "Y Max (m):",
        "Y Min (m):",
        "Refresh Rate ():",
    ]
    plot_params_defaults = ["Y", 10.0, 10.0, -10.00, 10.0, -10.0, 60.0]
    (frm_plot_params_entries, plot_param_entries) = create_entry_column(
        master=frm_plot_params,
        label_list=plot_params_labels,
        entry_width=float_entry_width,
        default_values=plot_params_defaults,
    )

    #   Organize the control trajectory parameter elements
    plot_params_title.grid(row=0, column=0, sticky="w")
    frm_plot_params_entries.grid(row=1, column=0, sticky="w")

    # Organize the top-level frames
    frm_sine_params.grid(row=0, column=0, sticky="nw")
    frm_cntrl_params.grid(row=0, column=1, sticky="nw")
    frm_sim_params.grid(row=1, column=0, sticky="nw")
    frm_plot_params.grid(row=1, column=1, sticky="nw")
    btn_run_sim = tk.Button(master=window, text="Run sim!")
    btn_run_sim.grid(row=2, column=1, sticky="ne", padx=10, pady=10)

    # Run the application
    window.mainloop()


if __name__ == "__main__":
    make_gui()
