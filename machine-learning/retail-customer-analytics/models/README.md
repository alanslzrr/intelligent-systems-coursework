# Models

The files are written by the notebooks and ignored by Git (`models/*.pkl`).

| File | Written by | Content |
| --- | --- | --- |
| `pipeline_clasificacion_sin_leakage.pkl` | Notebook 01B | Preprocessing and logistic regression, `class_weight={0: 1, 1: 7}` |
| `pipeline_regresion_sin_leakage.pkl` | Notebook 01B | Preprocessing and gradient boosting regressor on `log1p(gasto_total)` |
| `pipeline_metadata.pkl` | Notebook 01B | Column lists, decision threshold (0.35) and metrics |
| `pipeline_clustering.pkl` | Notebook 02 | Preprocessing, PCA and K-Means (K = 2) |
| `lr_balanced_classification.pkl` | Notebook 02 | Gradient boosting classifier of the comparison; the notebook names the file after the best model but stores this one |
