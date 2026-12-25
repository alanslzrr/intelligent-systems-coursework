# Elevator Dynamics Discovery

A digital twin needs the equations of the machine it represents, and most machines come without them. This project obtains them from the outside: with the barometer of a phone, two trips in an elevator are enough to discover a system of differential equations that reproduces the ride, with no access to the motor or its controller.

The method is SINDy (sparse identification of nonlinear dynamics), which looks for the equation with the fewest terms that still explains the data.

**[Open the live twin](https://alanslzrr.github.io/intelligent-systems-coursework/elevator/)**: change the complexity of the equation, integrate it in the browser and compare it with the recording.

![Recorded and simulated height and velocity in the ascent and the descent](figures/discovered-dynamics.png)

## Results

With `h` the height in metres and `v` the velocity in m/s:

| Trip | Discovered system | Terms | RMSE of height | RMSE of velocity |
| --- | --- | ---: | ---: | ---: |
| Ascent, +7.74 m | `dh/dt = −0.0123 + 1.0698 v − 0.0777 v²`<br>`dv/dt = 0.1960 − 0.0512 h` | 5 | 0.091 m | 0.030 m/s |
| Descent, −8.77 m | `dh/dt = 0.9839 v`<br>`dv/dt = 0.3405 v + 0.0772 h v` | 3 | 0.568 m | 0.110 m/s |

The errors come from integrating the system from its first measured state, not from predicting one step ahead. A small mistake in the equation would accumulate along the whole trip.

The velocity is computed from the height, so `dh/dt ≈ v` is expected, and recovering it checks the method. The reading with physical meaning is in the ascent: the acceleration falls linearly with height, as if a spring slowed the cabin near its floor.

![Vertical acceleration of both trips, with the start and the braking pulses marked](figures/acceleration-phases.png)

## Method

```mermaid
flowchart LR
    phone[Phone<br/>barometer] --> align[Common grid<br/>of one second]
    align --> sweep[SINDy<br/>2 degrees × 7 thresholds]
    sweep --> integrate[Integration from the<br/>first moving state]
    integrate --> filter{Stable and<br/>within the limits?}
    filter -- yes --> choose[Fewest terms]
    filter -- no --> discard[Discarded]
```

1. **Alignment.** The equations use only the barometer; the accelerometer marks the start and the braking pulses of the figure above. The app samples height and velocity at different instants. Both are taken to one grid.
2. **Sweep.** Polynomials of degree 2 and 3 with seven sparsity thresholds give 14 candidates per trip.
3. **Test by integration.** Each candidate is integrated with an adaptive method. It is eligible if the error stays below 10 % of the range in height and 15 % in velocity: 8 candidates in the ascent and 7 in the descent.
4. **Selection.** The eligible candidate with the fewest terms is kept. Accuracy only decides between models of the same size.

Every candidate is in [`results/candidates.csv`](results/candidates.csv).

## Repository structure

```text
elevator-dynamics-discovery/
├── elevator_sindy.py    Alignment, sweep, selection, figures and export for the web
├── data/                Barometer and accelerometer of the two trips
├── figures/             Trajectories and acceleration phases
├── results/             Summary in JSON and the 28 candidates in CSV
└── requirements.txt     Pinned dependencies
```

## Getting started

Requirements: Python 3.12.

```bash
cd digital-twins/elevator-dynamics-discovery
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python elevator_sindy.py
```

To export the trips again for the live page: `python elevator_sindy.py --web ../../docs/elevator`.

## Limitations

- Each equation is fitted and evaluated on the same trip, of about ten seconds and with 12 and 14 grid points. The errors measure how well the system reproduces that ride, not how it predicts another one.
- The system describes the ride once the cabin moves. If the integration starts from the first sample, with the cabin still, the error of the ascent grows to 3.59 m, because nothing in the state says that the motor is about to start.
- Ascent and descent give different equations. A single model would need the target floor as an input.

## Context and authorship

Academic project by Alan Salazar, autumn 2026. The recordings are his own.

## Licence

The code and the recordings are distributed under the [MIT License](../../LICENSE) of the repository.
