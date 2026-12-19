# 📚 MLflow Notebooks - Complete MLflow Course

A comprehensive, hands-on course for learning **MLflow** with **MLflow 3.18+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to track, package, version and evaluate machine learning models with MLflow from scratch:

1. ✅ **Introduction & Fundamentals** - what MLflow is, tracking URIs, your first run
2. ✅ **Runs, Params & Metrics** - logging hyperparameters, metric histories, tags, nested runs
3. ✅ **Artifacts** - files, dicts, figures and tables attached to runs
4. ✅ **Experiments & Searching Runs** - organising work and querying it with `search_runs`
5. ✅ **Autologging** - letting MLflow log for you, and combining it with manual logging
6. ✅ **Models & Flavors** - the MLflow Model format, signatures, PyTorch and custom pyfunc models
7. ✅ **Model Registry & Aliases** - versions, aliases like `@champion`, promotion and rollback
8. ✅ **Model Evaluation** - `mlflow.models.evaluate`, custom metrics, validation thresholds
9. ✅ **End-to-End Project** - a complete sensor-forecasting workflow from data to registered model
10. ✅ **Production & Best Practices** - tracking servers, serving, datasets, reproducibility

---

## 📖 Course Structure

### 10 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | components, tracking URI, first run, MlflowClient | 🔰 Beginner | 45 min |
| [02_Runs_Params_and_Metrics.ipynb](./02_Runs_Params_and_Metrics.ipynb) | log_param(s), log_metric steps, tags, nested runs, metric history | 🔰 Beginner | 45 min |
| [03_Artifacts.ipynb](./03_Artifacts.ipynb) | log_text, log_dict, log_artifact(s), log_figure, log_table, download | 🔰 Beginner | 45 min |
| [04_Experiments_and_Searching_Runs.ipynb](./04_Experiments_and_Searching_Runs.ipynb) | experiments, tags, search_runs filters, order_by, delete/restore | 🔰→🎓 | 50 min |
| [05_Autologging.ipynb](./05_Autologging.ipynb) | mlflow.autolog, flavor autolog, configuration, manual + auto | 🔰→🎓 | 45 min |
| [06_Models_and_Flavors.ipynb](./06_Models_and_Flavors.ipynb) | MLmodel, signatures, pytorch flavor, pyfunc, custom PythonModel, LoggedModel | 🎓 Intermediate | 60 min |
| [07_Model_Registry_and_Aliases.ipynb](./07_Model_Registry_and_Aliases.ipynb) | register_model, versions, aliases, tags, rollback | 🎓 Intermediate | 50 min |
| [08_Model_Evaluation.ipynb](./08_Model_Evaluation.ipynb) | evaluate, classifier/regressor metrics, make_metric, MetricThreshold | 🎓 Intermediate | 60 min |
| [09_End_to_End_Project.ipynb](./09_End_to_End_Project.ipynb) | sweep → best run → pyfunc → registry → evaluate → batch predict | 🎓 Intermediate | 75 min |
| [10_Production_and_Best_Practices.ipynb](./10_Production_and_Best_Practices.ipynb) | tracking server, backend stores, serving, datasets, reproducibility | 🎓 Intermediate | 60 min |

**Total Course Time:** ~9 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No GPU, accounts or API keys needed — everything runs on CPU with synthetic data
- Basic Python and NumPy knowledge (Notebooks 06 and 09 use a tiny PyTorch model)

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

### 4. Look at your runs in the MLflow UI (optional)

From this folder, in a second terminal:

```bash
MLFLOW_ALLOW_FILE_STORE=true mlflow ui --backend-store-uri ./mlruns
```

Then open http://127.0.0.1:5000.

### 📝 About the tracking store

The notebooks log to a **local file store** (`./mlruns`) so nothing else needs to be installed or running.
MLflow 3 keeps the file store in *maintenance mode*: it works, but you must opt in with
`MLFLOW_ALLOW_FILE_STORE=true` (each notebook's Setup cell sets it). For real projects use a database
backend or a tracking server — Notebook 10 shows how.

---

## 📁 Project Structure

```
mlflow/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Runs_Params_and_Metrics.ipynb
├── 03_Artifacts.ipynb
├── 04_Experiments_and_Searching_Runs.ipynb
├── 05_Autologging.ipynb
├── 06_Models_and_Flavors.ipynb
├── 07_Model_Registry_and_Aliases.ipynb
├── 08_Model_Evaluation.ipynb
├── 09_End_to_End_Project.ipynb
├── 10_Production_and_Best_Practices.ipynb
├── README.md
└── Generated during course:
    ├── mlruns/      # MLflow file store: experiments, runs, artifacts, models, registry
    └── outputs/     # downloaded artifacts and scratch files
```

---

## 🎓 Learning Path

### For Beginners (New to MLflow)

1. **Start with Notebook 01** - see what a run is and where MLflow stores it
2. **Work through 02-05** - logging, artifacts, searching and autologging
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 09** - build the full train → register → evaluate workflow
6. **Return to advanced sections** later

### For Intermediate Students (Have MLflow experience)

1. **Skim Notebook 01** - review the MLflow 3 changes (LoggedModel, `name=` instead of `artifact_path=`)
2. **Focus on Notebooks 06-10** - models, registry, evaluation and production
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- The MLflow components and what problem each one solves
- Tracking URIs and the local file store
- Your first run with a param, a metric and a tag
- Reading runs back with `MlflowClient`

### Notebook 02: Runs, Params & Metrics
- `log_param` vs `log_params`, and why params are immutable
- Metric histories with `step` from a NumPy gradient-descent loop
- Tags, run names, nested runs and failed runs

### Notebook 03: Artifacts
- Text, JSON/YAML dicts, whole files and directories
- Matplotlib figures and tables
- Listing, downloading and loading artifacts back

### Notebook 04: Experiments & Searching Runs
- Creating experiments with tags
- `search_runs` filter strings, ordering and the pandas result
- Picking the best run of a sweep; deleting and restoring

### Notebook 05: Autologging
- `mlflow.autolog()` and per-library autologgers
- Configuring what gets logged
- Mixing autologging with your own `log_metric` calls

### Notebook 06: Models & Flavors
- The MLflow Model format: `MLmodel`, environment files, signatures
- Logging and loading a PyTorch model, natively and as pyfunc
- Writing a custom `PythonModel` with extra artifacts
- MLflow 3 `LoggedModel`s and `search_logged_models`

### Notebook 07: Model Registry & Aliases
- Registering models and creating versions
- Aliases (`@champion`, `@challenger`) instead of stages
- Promotion, rollback, tags and descriptions

### Notebook 08: Model Evaluation
- `mlflow.models.evaluate` for classifiers and regressors
- Custom metrics with `make_metric`
- Comparing a candidate to a baseline with `MetricThreshold`

### Notebook 09: End-to-End Project
- A sensor-temperature forecasting problem on synthetic data
- Hyperparameter sweep with nested runs, best-run selection
- Packaging preprocessing + model as one pyfunc, registering, aliasing and batch scoring

### Notebook 10: Production & Best Practices
- Backend stores, artifact stores and running `mlflow server`
- Serving with `mlflow models serve` and validating the request payload
- Logging datasets, code versions and environments for reproducibility

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, synthetic data
- No server needed: everything logs to a local folder

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import mlflow; print(mlflow.__version__)"
```

#### 2. "The filesystem tracking backend ... is in maintenance mode"

MLflow 3 refuses the file store unless you opt in. Run the Setup cell (it sets the variable), or export it
before starting Jupyter or `mlflow ui`:

```bash
export MLFLOW_ALLOW_FILE_STORE=true
```

#### 3. The MLflow UI shows no runs

The UI must point at the same store the notebooks write to. Start it **from this folder**:

```bash
MLFLOW_ALLOW_FILE_STORE=true mlflow ui --backend-store-uri ./mlruns
```

#### 4. "Run ... is already active"

A previous cell raised inside `mlflow.start_run()` without a `with` block. End it:

```python
mlflow.end_run()
```

#### 5. The kernel dies when a PyTorch cell runs (WSL + NVIDIA GPU)

Some WSL GPU driver setups crash PyTorch while it initialises CUDA. The course is CPU-only, so hide the GPU
before starting Jupyter:

```bash
export CUDA_VISIBLE_DEVICES=""
jupyter notebook
```

#### 6. Start again from a clean slate

Delete the generated folders; every notebook recreates what it needs:

```bash
rm -rf mlruns outputs
```

---

## 📚 Additional Resources

- [MLflow documentation](https://mlflow.org/docs/latest/)
- [MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/)
- [MLflow Model Registry](https://mlflow.org/docs/latest/ml/model-registry/)
- [MLflow Models](https://mlflow.org/docs/latest/ml/model/)
