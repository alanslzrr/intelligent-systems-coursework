# Classical Classification: Iris and WDBC

Comparison of six families of scikit-learn classifiers on two reference datasets: Iris (150 samples, three classes) and Breast Cancer Wisconsin Diagnostic, WDBC (569 samples, two classes). A support vector machine with an RBF kernel obtains the highest test scores: a macro F1 of 0.967 on Iris, equal to that of Gaussian naive Bayes, and an F1 of 0.976 on WDBC. The project uses Python, pandas, scikit-learn, Matplotlib, Seaborn and Jupyter.

![Pair plot of the four Iris measurements coloured by species: setosa is separated from the other two species, which overlap slightly](figures/iris_pairplot.png)

*Pair plot of the Iris measurements. Petal length and width separate setosa completely and the other two species partially. Source: `iris_alan_salazar.ipynb`.*

## Results

Each dataset is divided into 80% training and 20% test samples with stratification. The cross-validation (CV) scores are the mean of five folds of the training set.

| Model | Iris: CV macro F1 | Iris: test accuracy | WDBC: CV F1 | WDBC: test accuracy | WDBC: test F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| SVM, RBF kernel | **0.967** | **0.967** | 0.958 | **0.982** | **0.976** |
| Logistic regression | 0.958 | 0.933 | **0.962** | 0.974 | 0.964 |
| Best MLP by test score | 0.774 | 0.900 | 0.886 | 0.974 | 0.963 |
| k-nearest neighbours, k = 5 | 0.958 | 0.933 | 0.951 | 0.956 | 0.938 |
| Gaussian naive Bayes | 0.950 | **0.967** | 0.919 | 0.939 | 0.909 |
| Decision tree | 0.950 | 0.933 | 0.891 | 0.904 | 0.864 |
| Majority class | | 0.333 | | 0.632 | 0.000 |

The best MLP has hidden layers of 50 and 20 units on Iris, and of 100 and 50 units on WDBC. The positive class of WDBC is malignant. On its test set the SVM misclassifies two of 114 samples, one of each class.

![Bar chart of the WDBC test F1 of eleven models, from 0.976 for the SVM to about 0.61 for the MLP with ten hidden units](figures/wdbc_test_f1.png)

*Test F1 of all the models trained on WDBC, including six MLP sizes. Source: `wdbc_salazar-alan.ipynb`.*

## Method

1. Inspection of missing values, class balance and correlations.
2. Stratified split and scaling inside a scikit-learn `Pipeline`, fitted on training data only.
3. Five-fold stratified cross-validation of every model on the training set.
4. Training on the whole training set and evaluation on the test set.

## Repository structure

| Path | Content |
| --- | --- |
| [`datasets/iris/`](datasets/iris/) | Data and notebook of the Iris practice |
| [`datasets/breast-cancer-wisconsin-diagnostic/`](datasets/breast-cancer-wisconsin-diagnostic/) | Data and notebook of the WDBC practice |
| `datasets/brief-activity01.pdf` | Assignment brief |
| `figures/` | Figures exported from the notebooks |

## Getting started

```bash
cd advanced-machine-learning
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd classical-classification/datasets/iris
jupyter nbconvert --to notebook --execute --inplace iris_alan_salazar.ipynb
cd ../breast-cancer-wisconsin-diagnostic
jupyter nbconvert --to notebook --execute --inplace wdbc_salazar-alan.ipynb
```

The WDBC notebook writes `best_model_wdbc.pkl`, which is not included in the repository.

## Limitations

- The WDBC notebook selects the best model by its test F1, so the reported score is an optimistic estimate for the selected model. The cross-validation F1 would have selected logistic regression.
- The Iris test set has 30 samples; one error changes the accuracy by 3.3 points.
- Early stopping reserves part of the 120 Iris training samples for validation, which penalises the MLP.

## Context and authorship

Activity of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE). Notebooks by Alan Salazar. The datasets were published by R. A. Fisher (Iris) and by W. H. Wolberg, W. N. Street and O. L. Mangasarian (WDBC), and are distributed by the UCI Machine Learning Repository; the `.names` files contain the original documentation.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. The licence does not cover the datasets, which keep their own terms, or the assignment brief.
