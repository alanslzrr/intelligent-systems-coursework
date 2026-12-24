# Exploratory analysis scripts

Script version of the exploratory analysis in `proyecto_00_eda.ipynb`. Run it from the project folder:

```bash
python scripts/01_EDA/main_eda.py
```

| File | Purpose |
| --- | --- |
| `main_eda.py` | Loads the raw file, runs the modules below, imputes missing values, creates the derived variables and writes the tables |
| `00_eda_config.py` | Reads `config/config.yaml` and resolves the data and figure folders |
| `01_data_overview.py` | Dimensions, types, missing values, duplicates, cardinality, constant columns and negative amounts |
| `02_descriptive_statistics.py` | Descriptive tables and univariate distributions |
| `03_missing_values_analysis.py` | Missing values per variable |
| `04_additional_eda_plots.py` | Target balance, correlations, outliers, response rate by category and Mann-Whitney tests |

Tables are written to `data/interim/` and figures to `scripts/01_EDA/figures/`. Both are ignored by Git.
