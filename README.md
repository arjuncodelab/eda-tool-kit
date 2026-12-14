# Automated EDA, Data Cleaning & Memory Optimization Pipeline

A lightweight Python utility built with `pandas` and `numpy` to automate initial Exploratory Data Analysis (EDA), clean messy CSV datasets, and reduce DataFrame memory consumption.

---

## Pipeline Overview

Running the pipeline executes four sequential stages:

1. **Initial Data Summarization (`data_summarization`)** – Prints dataset dimensions, data types, descriptive statistics, and missing value counts/percentages.
2. **Data Cleaning (`cleaning_data`)** – Standardizes common placeholder strings (`'n/a'`, `'null'`, `'?'`, `'missing'`, etc.) to `NaN`, drops duplicate rows, imputes numeric columns with the **median**, and imputes categorical/text columns with the **mode**.
3. **Memory Optimization (`memory_optimization`)** – Parses specified date columns, downcasts integer columns to `Int32`, converts user-specified columns to `category`, and automatically converts low-cardinality text columns (`nunique < threshold`) to `category`.
4. **Final Verification (`data_summarization`)** – Re-runs the summary report so you can verify missing values and memory savings after processing.

---

## Quick Start

### 1. Run the Full Pipeline

Pass the path of your CSV file into `run_eda_pipeline()`:

```python
from your_script_name import run_eda_pipeline

df_cleaned = run_eda_pipeline("path/to/your_dataset.csv")
