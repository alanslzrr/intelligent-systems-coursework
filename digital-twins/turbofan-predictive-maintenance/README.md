# Turbofan Predictive Maintenance

An aircraft engine is repaired too early, which wastes useful life, or too late, which is unacceptable. This project comes from the need to know when an engine stops being healthy without having examples of every way it can fail: ten detectors learn only what a healthy engine looks like. Nine are compared on the same 20 engines, and the tenth is tested on a second fleet with changing flight conditions.

The best one is also one of the simplest. Hotelling's T² over a principal component analysis detects the 20 test engines, with a median warning of 54 flights before the failure and no false alarms, ahead of three neural networks. It is explained by sensor, exported to ONNX, connected to a Node-RED flow and published as a live page.

**[Open the live detector](https://alanslzrr.github.io/intelligent-systems-coursework/turbofan/)**: fly an engine until it fails, change the alarm rule and see which part of the engine explains the warning.

![Flights left when the alarm sounds for each detector and engine. PCA T² detects all 20 engines with a median of 54](figures/detection-lead.png)

## Results

Twenty engines of C-MAPSS FD001 kept out of the fit. The warning is the number of flights left when the alarm sounds, which needs three flights in a row above the threshold:

| Detector | Detected | Median warning | Shortest | False alarms |
| --- | ---: | ---: | ---: | ---: |
| **PCA, Hotelling's T²** | **20 of 20** | **54 flights** | **23** | **0** |
| Isolation Forest | 20 of 20 | 48.5 | 24 | 1 |
| One-Class SVM | 20 of 20 | 43.5 | 15 | 0 |
| LSTM autoencoder | 20 of 20 | 42 | 22 | 0 |
| Gaussian process per engine | 20 of 20 | 33.5 | 17 | 0 |
| TCN variational autoencoder | 19 of 20 | 30 | 4 | 1 |
| Z-score of one sensor | 20 of 20 | 26 | 14 | 0 |
| Dense autoencoder | 18 of 20 | 7 | 0 | 0 |
| PCA, Q residual | 1 of 20 | 1 | 1 | 0 |

The Gaussian process per engine is fitted on the first 60 % of the life of each test engine, so it can only give the alarm after that point.

With the six flight conditions of FD002, a mixture of Gaussian processes, one per condition, detects 52 of 52 engines with a median of 22.5 flights.

- **Why PCA wins.** The 14 sensors degrade together, so the wear appears as a large movement along the main components. The Q residual, which measures what the components do not explain, sees almost nothing.
- **What explains the warning.** The five sensors with the largest share are the core speed (17 %), the corrected core speed (12 %), the static pressure at the compressor outlet (8 %), the turbine outlet temperature (7 %) and the turbine coolant bleed (7 %). The simulated fault is in the high-pressure compressor.
- **How stable it is.** Moving the threshold between the 98th and the 99.5th percentile changes the median between 56 and 44 flights. The complete study is in [`results/ablations.csv`](results/ablations.csv).

![T² of one engine: flat during 100 flights and growing until the failure. The alarm sounds 55 flights before](figures/engine-replay.png)

### Does a foundation model help to predict the flights left?

[TimesFM 2.5](https://huggingface.co/google/timesfm-2.5-200m-pytorch), a model of 231 million parameters trained on time series, reads the last 30 flights of each sensor without any further training. A ridge regression predicts the remaining life from its internal representation, and another one from the plain readings:

| Input of the regression | FD001, RMSE | FD002, RMSE |
| --- | ---: | ---: |
| **Readings of the last 30 flights** | **14.7** | **17.2** |
| TimesFM, all the sensors | 17.7 | 19.1 |
| TimesFM, mean of the sensors | 18.2 | 22.1 |
| Constant, mean of the training set | 40.5 | 43.2 |

No: the plain readings give the smallest error in both cases. The embeddings contain information about the wear, since they are far better than a constant, but they add cost and lose accuracy.

## Method

```mermaid
flowchart LR
    data[C-MAPSS FD001<br/>100 engines] --> split[Split by engine]
    split --> healthy[80 engines<br/>first 60 % of life]
    split --> test[20 engines<br/>whole life]
    healthy --> fit[Scaler, PCA and<br/>99th percentile]
    fit --> score[T² of each flight]
    test --> score
    score --> rule[Average of 5 flights,<br/>3 in a row above]
    rule --> alarm[Alarm and share<br/>of each sensor]
    fit --> onnx[ONNX]
    onnx --> nodered[Node-RED]
    fit --> web[Live page]
```

- **Split by engine.** No engine appears in both parts, so the test measures new engines and not new flights of known ones.
- **Same rule for all.** Each detector gives one score per flight. The threshold is the 99th percentile of its scores on healthy flights, the average only looks back, and the alarm needs three flights in a row.
- **False alarm.** An alarm with more than 100 flights left.
- **Detectors.** Z-score of one sensor, PCA (T² and Q), Isolation Forest, One-Class SVM, three neural networks trained to rebuild healthy windows and two variants of Gaussian processes.

### Deployment

[`node-red/pca_t2_fd001.onnx`](node-red/pca_t2_fd001.onnx) takes the raw readings and returns the T². The alarm rule travels inside the model, so the program that uses it does not repeat any constant. Its results differ from scikit-learn by less than 10⁻¹².

[`node-red/flow.json`](node-red/flow.json) reads the flights of an engine, runs the model and shows the alarm. Executed in Node-RED 5.0, it gives the alarm for engine 13 at flight 108, 55 before the failure, as the Python version does.

## Data

[C-MAPSS](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data), turbofan engines simulated by NASA until they fail (Saxena, Goebel, Simon and Eklund, 2008). The program downloads it the first time and it is not stored in the repository.

## Repository structure

```text
turbofan-predictive-maintenance/
├── turbofan/
│   ├── data.py               Download, sensors and flight conditions
│   ├── protocol.py           Split, threshold, smoothing and alarm
│   ├── detectors.py          PCA, Isolation Forest, SVM and neural networks
│   ├── gaussian_process.py   Process per engine and per flight condition
│   └── deployment.py         Export to ONNX and to the live page
├── run_benchmark.py          Comparison, studies, figures and export
├── rul_probe.py              Remaining life with TimesFM
├── node-red/                 Flow and ONNX model
├── tests/                    9 tests
├── results/                  Tables in CSV and JSON
└── figures/                  Warning per engine and one complete life
```

## Getting started

Requirements: Python 3.12. The benchmark takes a few minutes on a laptop.

```bash
cd digital-twins/turbofan-predictive-maintenance
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_benchmark.py
python rul_probe.py              # downloads 0.9 GB and takes about 20 minutes
python rul_probe.py --subset FD002 --stride 12
python -m pytest
```

To use the flow, start Node-RED from this folder with `functionExternalModules` enabled, install `onnxruntime-node` and import `node-red/flow.json`.

## Limitations

- C-MAPSS is a simulation with a known fault and constant conditions in FD001. A real fleet has maintenance, sensor failures and more than one kind of wear.
- The healthy reference is the first 60 % of a life that is already known. In operation it would have to be chosen by age or after a repair.
- With 20 test engines, differences of a few flights between detectors are indicative.
- The threshold and the rule were studied on the same test engines, so the study describes their effect and does not select them.

## Context and authorship

Academic project by Alan Salazar, autumn 2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. C-MAPSS is a public dataset of NASA, and TimesFM is published by Google under the Apache License 2.0.
