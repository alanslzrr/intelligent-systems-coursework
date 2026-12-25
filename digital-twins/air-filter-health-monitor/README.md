# Air Filter Health Monitor

The air filter of a car is replaced by mileage because no sensor measures how dirty it is. This project comes from the need to decide with evidence instead: a digital twin learns how much air the engine takes in when the filter is clean, and the gap with the air that is really measured becomes a clogging index that raises the alarm when the filter must be replaced.

The twin uses only signals that any car already publishes through its OBD-II port. It is a mixture of three Gaussian processes, one per driving regime, trained on 209 samples of a real trip.

**[Open the live twin](https://alanslzrr.github.io/intelligent-systems-coursework/air-filter/)**: the fitted model runs in the browser. Move the engine, clog the filter and watch the alarm.

![Measured and expected air flow along the trip: both lines match while the filter is clean, and the measured flow falls below the expected one once clogging starts](figures/expected-flow.png)

## Results

Expected flow on the clean stretch that the model did not see (52 samples):

| Model | MAE (g/s) | RMSE (g/s) | R² |
| --- | ---: | ---: | ---: |
| **Mixture of three Gaussian processes** | **0.760** | **1.207** | **0.973** |
| Single Gaussian process | 0.870 | 1.564 | 0.954 |
| Mixture with a fixed length scale of 0.08 | 5.087 | 6.544 | 0.196 |
| Mixture with a fixed length scale of 40 | 0.776 | 1.193 | 0.973 |

Behaviour of the index while clogging grows from 0 to 25 %:

| Measure | Value |
| --- | ---: |
| Mean error of the clogging index | 2.6 percentage points |
| Instant at which the filter really crosses 20 % | 1,941 s |
| Alarm | 2,070 s, 129 s later |
| Flow efficiency at the end of the trip | 79.2 % |

Almost a third of the error is delay: the index averages the last five minutes, and compared with the clogging of that same window its error is 1.8 points.

![Flow efficiency of the filter along the trip, the 80 % replacement level and the instant of the alarm](figures/filter-efficiency.png)

## Method

```mermaid
flowchart LR
    obd[OBD-II signals<br/>speed, rpm, load,<br/>pressure, temperature] --> gate[Gate<br/>logistic regression]
    obd --> experts[Three Gaussian processes<br/>urban, road, high load]
    gate --> mix[Expected flow<br/>and uncertainty]
    experts --> mix
    maf[Measured air flow] --> index[Clogging index<br/>five-minute window]
    mix --> index
    index --> alarm[Alarm if the index stays<br/>above 20 % for one minute]
```

1. **Regimes.** The gate reads speed and load and decides how much each expert counts. It assigns the right regime to 51 of the 52 clean test samples.
2. **Experts.** Each Gaussian process has one length scale per input (rpm, load, manifold pressure and intake temperature), so it learns which signals matter in its regime. The variance of the mixture includes the disagreement between experts.
3. **Index.** `d = 1 − measured flow / expected flow`, computed on the sums of the last five minutes. It only looks back, as a real monitor would.
4. **Alarm.** A single high value is not enough: the index must stay above 20 % for a whole minute.

The trip is ordered in time. The first 40 % fits the model, the next 10 % validates it with a clean filter and the rest tests the index.

## Data

[`data/trip_s11.csv`](data/trip_s11.csv) is one trip of 36 minutes from [OBDII-DS3](https://www.kaggle.com/datasets/cephasax/obdii-ds3) (CC0), with a reading every few seconds.

The dataset has no trip with a filter known to be dirty. In the second half the reported flow is therefore lowered by a known fraction, with 2 % of sensor noise. That imposed fraction is the reference that measures the error of the index.

## Repository structure

```text
air-filter-health-monitor/
├── air_filter_twin.py   Data, model, index, alarm, figures and export for the web
├── data/trip_s11.csv    Trip used by the twin
├── figures/             Expected flow and filter efficiency
├── results/             Metrics in JSON
└── requirements.txt     Pinned dependencies
```

The live page is in [`docs/air-filter`](../../docs/air-filter/) and evaluates the same model in JavaScript, with a maximum difference of 0.00003 g/s from scikit-learn.

## Getting started

Requirements: Python 3.12.

```bash
cd digital-twins/air-filter-health-monitor
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python air_filter_twin.py
```

To export the model again for the live page: `python air_filter_twin.py --web ../../docs/air-filter`.

## Limitations

- Clogging is imposed on the signal. A dirty filter also changes pressure and load, and this simulation does not include it.
- The model comes from one car and one trip of 36 minutes. Another engine needs its own clean reference.
- With 52 clean test samples, the difference between the mixture and the single process is indicative.

## Context and authorship

Academic project by Alan Salazar, autumn 2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. The trip keeps the CC0 dedication of OBDII-DS3.
