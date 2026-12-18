# 📚 Evidently Notebooks - Complete Evidently Course

A comprehensive, hands-on course for learning **Evidently** with **Evidently 0.7+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to evaluate, test and monitor data and machine learning models with Evidently from scratch:

1. ✅ **Introduction & Fundamentals** - why models go stale, `Report`, `run`, your first drift report
2. ✅ **Datasets & Data Definitions** - `Dataset.from_pandas`, column types, `DataDefinition`, task mappings
3. ✅ **Data Drift Reports** - `DataDriftPreset`, `ValueDrift`, drift methods and thresholds
4. ✅ **Data Quality & Summary** - `DataSummaryPreset`, missing values, ranges, lists, duplicates
5. ✅ **Regression & Classification Quality** - `RegressionPreset`, `ClassificationPreset`, dummy baselines
6. ✅ **Tests & Conditions** - `lt`/`gte`/`eq`, `Reference`, `include_tests`, pass/fail gates
7. ✅ **Custom Metrics & Descriptors** - `CustomColumnDescriptor`, text descriptors, your own `SingleValueMetric`
8. ✅ **Monitoring Over Time** - snapshots, a local `Workspace`, projects, dashboard panels, trends
9. ✅ **End-to-End Project** - a weekly shop-sales monitoring job from raw data to a go/no-go verdict
10. ✅ **Production & Best Practices** - batch jobs, saving and reloading snapshots, alerting, CI gates

---

## 📖 Course Structure

### 10 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | reference vs current, Report, Snapshot, save_html, dict() | 🔰 Beginner | 45 min |
| [02_Datasets_and_Data_Definitions.ipynb](./02_Datasets_and_Data_Definitions.ipynb) | Dataset.from_pandas, column types, DataDefinition, Regression, BinaryClassification | 🔰 Beginner | 45 min |
| [03_Data_Drift_Reports.ipynb](./03_Data_Drift_Reports.ipynb) | DataDriftPreset, ValueDrift, DriftedColumnsCount, methods, thresholds | 🔰 Beginner | 50 min |
| [04_Data_Quality_and_Summary.ipynb](./04_Data_Quality_and_Summary.ipynb) | DataSummaryPreset, ValueStats, MissingValueCount, InRange/InList, duplicates | 🔰→🎓 | 50 min |
| [05_Regression_and_Classification_Quality.ipynb](./05_Regression_and_Classification_Quality.ipynb) | RegressionPreset, ClassificationPreset, MAE, F1, RocAuc, Dummy metrics | 🔰→🎓 | 60 min |
| [06_Tests_and_Conditions.ipynb](./06_Tests_and_Conditions.ipynb) | lt/gte/eq/is_in, Reference, include_tests, preset tests, is_critical | 🎓 Intermediate | 50 min |
| [07_Custom_Metrics_and_Descriptors.ipynb](./07_Custom_Metrics_and_Descriptors.ipynb) | descriptors, CustomColumnDescriptor, TextEvals, SingleValueMetric | 🎓 Intermediate | 60 min |
| [08_Monitoring_Over_Time.ipynb](./08_Monitoring_Over_Time.ipynb) | timestamps, tags, Workspace, projects, add_run, dashboard panels | 🎓 Intermediate | 60 min |
| [09_End_to_End_Project.ipynb](./09_End_to_End_Project.ipynb) | weekly batches → quality + drift + model checks → workspace → verdict | 🎓 Intermediate | 75 min |
| [10_Production_and_Best_Practices.ipynb](./10_Production_and_Best_Practices.ipynb) | batch job function, dumps/load, alerts, CI exit codes, report hygiene | 🎓 Intermediate | 60 min |

**Total Course Time:** ~9 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No GPU, no accounts, no API keys: every notebook uses **synthetic pandas DataFrames**
- Basic Python and pandas knowledge

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Start Jupyter

```bash
jupyter notebook
```

### 3. Begin with Notebook 01

Open `01_Introduction_and_Fundamentals.ipynb` and work through the notebooks in order.

---

## 📁 Project Structure

```
evidently/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Datasets_and_Data_Definitions.ipynb
├── 03_Data_Drift_Reports.ipynb
├── 04_Data_Quality_and_Summary.ipynb
├── 05_Regression_and_Classification_Quality.ipynb
├── 06_Tests_and_Conditions.ipynb
├── 07_Custom_Metrics_and_Descriptors.ipynb
├── 08_Monitoring_Over_Time.ipynb
├── 09_End_to_End_Project.ipynb
├── 10_Production_and_Best_Practices.ipynb
└── Generated during course:
    └── outputs/                  # HTML + JSON reports, snapshots
        ├── workspace/            # local Evidently workspace (Notebook 08)
        ├── project_workspace/    # workspace for the project (Notebook 09)
        └── prod/                 # batch-job snapshots (Notebook 10)
```

---

## 🎓 Learning Path

### For Beginners (New to Evidently)

1. **Start with Notebook 01** - see a full report in five lines before learning the pieces
2. **Work through 02-05** - datasets, drift, data quality and model quality
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 09** - build a weekly monitoring job end to end
6. **Return to advanced sections** later

### For Intermediate Students (Have Evidently experience)

1. **Skim Notebook 01** - the 0.7 API (`Report.run` returns a `Snapshot`) differs from 0.4
2. **Focus on Notebooks 06-10** - tests, custom metrics, workspaces and production
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- Reference vs current data, and why models degrade silently
- `Report([...]).run(current, reference)` returns a **Snapshot**
- Saving HTML, reading values with `snapshot.dict()`

### Notebook 02: Datasets & Data Definitions
- `Dataset.from_pandas` and automatic type inference
- Explicit `DataDefinition`: numerical, categorical, text, datetime, id columns
- `Regression` and `BinaryClassification` task mappings

### Notebook 03: Data Drift Reports
- `DataDriftPreset` on a sensor dataset with injected drift
- Per-column `ValueDrift` with different statistical methods
- `drift_share` and per-method thresholds

### Notebook 04: Data Quality & Summary
- `DataSummaryPreset` and `ValueStats` for one column
- Missing values, out-of-range values, unexpected categories, duplicate rows

### Notebook 05: Regression & Classification Quality
- `RegressionPreset` and single metrics (MAE, RMSE, R²)
- Binary classification with probabilities, thresholds, `ClassificationPreset`
- Dummy baselines to sanity-check a model

### Notebook 06: Tests & Conditions
- Conditions (`lt`, `gte`, `eq`, `is_in`) attached to metrics
- `Reference(relative=…)` conditions learned from reference data
- Non-critical warnings and turning results into a pass/fail gate

### Notebook 07: Custom Metrics & Descriptors
- Built-in text descriptors (`TextLength`, `WordCount`, `Contains`)
- `CustomColumnDescriptor` for row-level checks
- Writing your own `SingleValueMetric`

### Notebook 08: Monitoring Over Time
- Snapshots with timestamps, tags and metadata
- A local `Workspace`, projects and runs
- Dashboard panels and plotting a metric trend with pandas

### Notebook 09: End-to-End Project
- Eight weeks of shop sales with a slowly drifting price and a broken week
- Quality, drift and model checks combined in one report
- A go/no-go verdict per week

### Notebook 10: Production & Best Practices
- A reusable batch-monitoring function
- `dumps` / `Snapshot.load` round trip and small JSON summaries
- Alerting, CI exit codes and choosing thresholds

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, synthetic data with drift injected on purpose

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import evidently; print(evidently.__version__)"
```

#### 2. `ImportError: cannot import name 'infer_dtype_from_object'`

Evidently 0.7.23 still imports a pandas helper that **pandas 3** removed. Every notebook's Setup cell
restores it before importing Evidently:

```python
import pandas.core.dtypes.common as pd_common
pd_common.infer_dtype_from_object = lambda dtype: np.dtype(dtype).type
```

If you use pandas 2.x you don't need it (the `hasattr` guard skips it).

#### 3. Code from old tutorials fails (`ColumnMapping`, `TestSuite`, `evidently.metric_preset`)

Those are the **0.4-era API**. In 0.7 use `DataDefinition` + `Dataset`, `Report(..., include_tests=True)`
and `evidently.presets`. The old API still lives under `evidently.legacy`, but this course doesn't use it.

#### 4. `ValueError: No regression 'default' in data definition`

You passed raw DataFrames to `report.run(...)`, so Evidently inferred the columns but not the task.
Wrap them with `Dataset.from_pandas(df, data_definition=DataDefinition(regression=[Regression(...)]))`.

#### 5. The HTML report is blank in the notebook

Open the saved file from `outputs/` in a browser instead; some notebook front-ends block the report's scripts.

---

## 📚 Additional Resources

- [Evidently documentation](https://docs.evidentlyai.com/)
- [Evidently GitHub](https://github.com/evidentlyai/evidently)
- [All metrics and presets](https://docs.evidentlyai.com/metrics/all_metrics)
