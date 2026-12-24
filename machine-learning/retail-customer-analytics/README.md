# Retail Customer Analytics

Analysis of 1,989 customer records of a supermarket chain with three objectives: predicting the response to a marketing campaign, segmenting customers, and estimating total spending. The final classifier, a weighted logistic regression, reaches a ROC-AUC of 0.953 and selects 14.8% of the test customers to recover 81% of the responses. K-Means separates two overlapping segments (silhouette 0.263), and gradient boosting estimates total spending with a test R² of 0.893. The project uses Python, pandas, scikit-learn, HDBSCAN, Yellowbrick, SciPy, Matplotlib, Seaborn and Jupyter.

![Six box plots comparing the two K-Means clusters: cluster 0 has higher income, spending and number of purchases, while age and recency overlap](images/modelos_distribucion_variables_claves_por_cluster.png)

*Distribution of six variables in the two K-Means clusters. Income, spending and purchases separate the groups; age and recency do not. Source: `proyecto_02_modelos.ipynb`.*

## Results

Customers enrolled before 2014 form the training set (1,508) and those enrolled in 2014 form the test set (474, of whom 43 responded).

| Task | Model | Metric | Result | Baseline |
| --- | --- | --- | ---: | ---: |
| Campaign response | Logistic regression, class weights 1:7, threshold 0.35 | ROC-AUC (test) | **0.953** | 0.500 |
| | | Average precision (test) | **0.606** | 0.091 |
| | | Precision / recall / F1 (test) | 0.50 / 0.81 / 0.62 | 0 / 0 / 0 |
| | | Accuracy (test) | 0.909 | 0.909 |
| | | ROC-AUC (5-fold cross-validation on training) | 0.895 ± 0.018 | 0.500 |
| Total spending | Gradient boosting on `log1p` of the target | R² (test) | **0.893** | -0.057 |
| | | MAE (test) | **95.41** | 517.13 |
| | | RMSE (test) | **185.36** | 581.43 |
| Segmentation | PCA (15 components) and K-Means, K = 2 | Silhouette, all 1,982 customers | 0.263 | Not applicable |

The baselines are the majority class (no response) for classification and the training mean for regression. The training median is a stronger baseline for the absolute error, with an MAE of 456.55. The accuracy of the classifier equals that of the majority class, so the model is useful for ranking and selecting customers, not for raising accuracy. Amounts are in the unit of the dataset, whose currency is not documented.

### Classifiers compared

| Classifier (test set) | ROC-AUC | Precision | Recall | F1 | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic regression, weights 1:7, threshold 0.35 (final) | 0.953 | 0.500 | 0.814 | 0.619 | 0.909 |
| Logistic regression, balanced weights | 0.949 | 0.521 | 0.581 | 0.549 | 0.914 |
| Logistic regression, no weights | 0.949 | 0.636 | 0.326 | 0.431 | 0.922 |
| Gradient boosting | 0.928 | 0.531 | 0.395 | 0.453 | 0.914 |
| Random forest | 0.922 | 0.800 | 0.093 | 0.167 | 0.916 |

All rows except the first use the default threshold of 0.5. The final model selects 70 of the 474 test customers and finds 35 of the 43 responses, 5.5 times the response rate of a random selection.

![Cumulative gain curve and lift by cumulative decile of the gradient boosting classifier on the test set](images/modelos_analisis_umbral_curva_ganancia_gradient_boosting.png)

*Cumulative gain and lift of the gradient boosting classifier of the comparison on the test set. Contacting the highest-scored 20% of customers reaches 86% of the responses. Source: `proyecto_02_modelos.ipynb`.*

### Segments

| Segment | Customers | Mean spending | Mean income | Mean purchases | Mean monthly web visits | Response rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 740 (37.3%) | 1,241 | 71,405 | 21.5 | 3.7 | 21.9% |
| 1 | 1,242 (62.7%) | 191 | 39,672 | 10.4 | 6.3 | 9.5% |

The elbow method suggested K = 4 and the silhouette K = 2; the latter was chosen. DBSCAN found one cluster and 8.3% noise, and HDBSCAN two clusters and 30.9% noise, which is consistent with diffuse boundaries.

## Method

```mermaid
flowchart LR
    raw["Raw file<br/>1,989 x 38"] --> eda["Notebook 00<br/>imputation, features"]
    eda --> clean["Notebook 01B<br/>cleaning, 1,982 x 48"]
    clean --> split{"Enrolment year"}
    split -->|"before 2014"| train["Training set<br/>1,508"]
    split -->|"2014"| test["Test set<br/>474"]
    train --> pipe["Pipelines<br/>one-hot, log1p, scaling"]
    pipe --> clf["Logistic regression<br/>campaign response"]
    pipe --> reg["Gradient boosting<br/>total spending"]
    test --> evaluation["Test metrics"]
    clf --> evaluation
    reg --> evaluation
    clean --> seg["Notebook 02<br/>PCA, K-Means, DBSCAN, HDBSCAN"]
```

- **Cleaning.** Four records with impossible ages (over 120 years) or a placeholder income (666,666) and three customers without purchases are removed.
- **Preprocessing.** One-hot encoding, `log1p` and standardisation belong to scikit-learn pipelines fitted on the training set only.
- **Classification.** Five configurations are compared. Class weights and a lower threshold trade precision for recall, because only 14.1% of customers responded.
- **Regression.** Every variable derived from spending is excluded from the predictors, including the average ticket and the spending proportions.
- **Drift.** A Kolmogorov-Smirnov test finds a different distribution of the online purchase ratio in the two periods (p < 0.001), and no significant difference for income or recency.

## Repository structure

| Path | Content |
| --- | --- |
| `proyecto_00_eda.ipynb` | Exploratory analysis, imputation and feature engineering |
| `proyecto_01B_preprocesamiento_correcto.ipynb` | Cleaning, split, pipelines, final classification and regression models |
| `proyecto_02_modelos.ipynb` | Classifier comparison, clustering and discussion |
| `proyecto_03_inferencia.ipynb` | Application of the saved pipelines to a second file |
| [`docs/report.es.md`](docs/report.es.md) | Full project report in Spanish |
| [`scripts/`](scripts/) | Script version of the exploratory analysis and baseline comparison |
| [`data/`](data/), [`models/`](models/), [`results/`](results/) | Raw data and output folders of the notebooks |
| [`config/`](config/), [`images/`](images/) | Configuration of the scripts and figures exported from the notebooks |

## Getting started

The results were reproduced with Python 3.12 and the versions bounded in `requirements.txt`. With pandas 3 the imputed enrolment dates change and the metrics differ.

```bash
cd machine-learning/retail-customer-analytics
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

jupyter nbconvert --to notebook --execute --inplace proyecto_00_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace proyecto_01B_preprocesamiento_correcto.ipynb
jupyter nbconvert --to notebook --execute --inplace proyecto_02_modelos.ipynb
python scripts/evaluate_baselines.py
```

The notebooks must run in this order. `proyecto_03_inferencia.ipynb` needs `data/proy_supermercado_test.csv`, which is not included; its stored output reports a ROC-AUC of 0.942, a recall of 0.904 and an accuracy of 0.818 on 324 customers, against a majority-class accuracy of 0.840.

## Limitations

- The test set contains 43 responses, so its precision and recall are uncertain.
- The search that led to the class weight (7) and the threshold (0.35) is not stored in the notebooks.
- Medians and modes used for imputation are computed on the whole file before the split. This includes 79 records that hold identifiers only, whose target is set to "no response".
- The split follows the enrolment year, not the date of the campaign. Spending and purchases refer to the same period, so the regression estimates current, not future, spending.
- The silhouette of 0.263 indicates overlapping segments, and it has no external validation.
- The source of the data was not documented in the coursework. The non-empty records match those of the public marketing campaign dataset distributed on Kaggle as "Customer Personality Analysis".

## Context and authorship

Final project of the Machine Learning course at Universidad Intercontinental de la Empresa (UIE), A Coruña, December 2025. It was developed by a team of four students, among them Alan Ariel Salazar. Notebooks and report are in Spanish.

## Licence

This project is the joint work of four authors. The [MIT License](../../LICENSE) of the repository does not cover it, and the repository includes no licence for its reuse. The dataset is third-party material.
