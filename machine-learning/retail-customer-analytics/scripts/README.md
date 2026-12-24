# Scripts

| Path | Purpose |
| --- | --- |
| [`01_EDA/`](01_EDA/) | Script version of `proyecto_00_eda.ipynb`: cleaning, feature engineering, statistics and figures |
| `evaluate_baselines.py` | Compares the final classification and regression models with trivial predictors on the test set |

```bash
python scripts/01_EDA/main_eda.py
python scripts/evaluate_baselines.py   # after notebooks 00 and 01B
```

`main_eda.py` writes its own `data/interim/supermercado_limpio.csv`. Run notebook 01B again after it and before notebook 02 or `evaluate_baselines.py`.
