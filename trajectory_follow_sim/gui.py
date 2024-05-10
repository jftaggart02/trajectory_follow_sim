"""Testing Python GUI"""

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


def run_gui():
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
    cntrl_params_title = tk.Label(master=frm_cntrl_params, text="Controller Parameters")

    #   Buttons for control param type

    #   Labelled entries for the parameters
    cntrl_params_labels = [
        "Max Velocity (m/s):",
        "Proportional Gain:",
        "Derivative Gain:",
        "Point Distance (m):",
    ]

    # Organize the top-level frames
    frm_sine_params.grid(row=0, column=0, sticky="w")

    # Run the application
    window.mainloop()


if __name__ == "__main__":
    run_gui()
