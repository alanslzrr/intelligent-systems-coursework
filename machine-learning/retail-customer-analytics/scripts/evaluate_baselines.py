"""Compares the final classification and regression models with trivial predictors.

Run it from the project folder after executing proyecto_00_eda.ipynb and
proyecto_01B_preprocesamiento_correcto.ipynb, which write the inputs:
    python scripts/evaluate_baselines.py
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
                             mean_absolute_error, mean_squared_error, r2_score)

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/interim/supermercado_limpio.csv")
classifier = joblib.load(ROOT / "models/pipeline_clasificacion_sin_leakage.pkl")
regressor = joblib.load(ROOT / "models/pipeline_regresion_sin_leakage.pkl")
metadata = joblib.load(ROOT / "models/pipeline_metadata.pkl")

train, test = df[df["anio_alta"] < 2014], df[df["anio_alta"] >= 2014]

y = test["respuesta"]
scores = classifier.predict_proba(test[metadata["raw_feature_names"]])[:, 1]
selected = scores >= metadata["clf_threshold"]
print(f"Classification, test set: {len(y)} customers, {y.sum()} responses")
print(f"  majority class  accuracy {(y == 0).mean():.4f}  average precision {y.mean():.4f}")
print(f"  final model     accuracy {accuracy_score(y, selected):.4f}  "
      f"average precision {average_precision_score(y, scores):.4f}")
print(f"  confusion matrix {confusion_matrix(y, selected).tolist()}")
print(f"  selected {selected.mean():.1%} of customers, lift {y[selected].mean() / y.mean():.2f}")


def report(name, prediction):
    actual = test["gasto_total"]
    print(f"  {name:<15} R2 {r2_score(actual, prediction):7.4f}  "
          f"MAE {mean_absolute_error(actual, prediction):7.2f}  "
          f"RMSE {np.sqrt(mean_squared_error(actual, prediction)):7.2f}")


print("Regression of total spending, test set")
report("training mean", np.full(len(test), train["gasto_total"].mean()))
report("training median", np.full(len(test), train["gasto_total"].median()))
report("final model", np.expm1(regressor.predict(test[metadata["reg_raw_feature_names"]])))
