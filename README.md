# trajectory_follow_sim

This package simulates a robot following a sinusodial trajectory. The simulator supports three types of controllers:
- Input/output (controls a point in front of robot)
- Input/output zero error (input/output control, but the trajectory is remapped so there is zero steady-state error)
- Dynamic Feedback (uses both trajectory position and dynamics as feedback)

The robot model is a simple unicycle model.

## Contents:
- [Installation](#Installation)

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
5. Run demo
```
sim-example
```
