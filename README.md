# trajectory_follow_sim

This package simulates a robot following a sinusodial trajectory. The simulator supports three types of controllers:
- Input/output (controls a point in front of robot)
- Input/output zero error (input/output control, but the trajectory is remapped so there is zero steady-state error)
- Dynamic Feedback (uses trajectory position, velocity, and acceleration as feedback)

The robot model is a simple unicycle model.

## Contents:
- [Installation](#installation)
- [GUI Instructions](#gui-instructions)
- [A Note on Controller Parameters](#a-note-on-controller-parameters)

## Installation:

1. Clone the repository
```
git clone https://gitlab.com/utahstate/droge-robotics/sandbox/josh-taggart/trajectory_follow_sim.git
```
2. Enter the repository root
```
cd trajectory_follow_sim
```
3. Create and activate virtual environment
```
python3 -m venv venv
. ./venv/bin/activate
```
4. Use pip to install
```
python3 -m pip install .
```
5. Run demo. If installation was successful, a graph window will open and display an animation of the robot following a trajectory.
```
trajectory-sim-example
```

## GUI Instructions:

1. Follow the installation instructions above.
2. Run the command
```
trajectory-sim-gui
```
3. A GUI window will open containing parameter inputs. Set the parameters as desired, then click "Run Sim!"
4. To re-run the simulation, close the graph window, set the parameters, and click "Run Sim!"  

**Note:** The GUI window will freeze while the simulator runs and while the graph window is open 

## A Note on Controller Parameters

Input/output Controller:
- The controller parameters that apply are **proportional gain** and **point distance**.
- A higher proportional gain makes the controller converge to the trajectory sooner.
- A shorter point distance produces less steady-state error.

Input/output Zero Error Controller:
- The controller parameters that apply are **proportional gain** and **point distance**.
- A higher proportional gain and shorter point distance make the controller converge to the trajectory sooner.
- There will be no steady-state error, regardless of point distance, assuming that the controller converges to the trajectory.

Dynamic Feedback Controller:
- The controller parameters that apply are **proportional gain** and **derivative gain**.
- Setting both gains equal seems to work best. Higher gains make the controller converge to the trajectory sooner.