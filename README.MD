# BeamPilot

BeamPilot is an autonomous driving research and development
project built in Python using BeamNG.tech and BeamNGpy.

The project's objective is to progressively develop and evaluate
autonomous driving features within a physics-based simulation
environment.

## Current Features

- Programmatic simulation initialization
- Multi-vehicle scenario generation
- Throttle, braking and steering control
- Real-time vehicle telemetry
- Three-dimensional velocity calculations
- Feedback-based vehicle stopping
- Direction-based target vehicle positioning
- Real-time Euclidean distance monitoring

## Technology Stack

- Python 3.13.7
- BeamNG.tech 0.39.4
- BeamNGpy 1.36
- Git

## Development Roadmap

- [x] Phase 0 — Simulation integration and vehicle control
- [ ] Phase 1 — Automatic Emergency Braking
- [ ] Phase 2 — Adaptive Cruise Control
- [ ] Phase 3 — Computer Vision and Lane Detection
- [ ] Phase 4 — Lane Centering
- [ ] Phase 5 — Autonomous Highway Driving
- [ ] Phase 6 — Traffic Light Recognition
- [ ] Phase 7 — Stop Sign Recognition
- [ ] Phase 8 — Waypoint Navigation
- [ ] Phase 9 — Intersection Navigation
- [ ] Phase 10 — Autonomous City Driving

## Installation

A compatible installation of BeamNG.tech is required.

Clone the repository:

```bash
git clone https://github.com/Hasnain-N-Syed/BeamPilot.git
cd BeamPilot
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Update the BeamNG.tech installation path in main.py
to match your local installation.

Run the simulation:

```bash
python main.py
```

## Current Experiment

Two vehicles are spawned approximately 50 meters apart
on the Small Grid map.

The ego vehicle accelerates toward a stationary target while
continuously monitoring its speed and separation distance.

After a predetermined acceleration interval, the vehicle
applies its brakes until its measured speed falls below
0.1 m/s.

## Current Limitations

- Vehicle positions are retrieved directly from simulator data.
- Braking initiation is currently time-based.
- Obstacle detection and collision prediction are under development.
- Testing is limited to simulated environments.

## Author

Hasnain Syed
Data Science | University of California, Berkeley

## Disclaimer

This project is intended exclusively for simulation,
education and experimentation.