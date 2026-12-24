# Breast Cancer Wisconsin Diagnostic

| File | Content |
| --- | --- |
| `wdbc_salazar-alan.ipynb` | Exploration, cross-validation, test evaluation and confusion matrix |
| `wdbc.data` | 569 samples (357 benign, 212 malignant) with 30 features computed from cell nuclei images |
| `wdbc.names` | Original documentation |

The best test result is an F1 of 0.976 with an RBF support vector machine, selected by its test score. The comparison is in the [README of the practice](../../README.md). Running the notebook writes `best_model_wdbc.pkl`, which is not included.
