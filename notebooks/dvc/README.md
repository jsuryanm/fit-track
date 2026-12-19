# 📚 DVC Notebooks - Complete DVC Course

A comprehensive, hands-on course for learning **DVC (Data Version Control)** with **DVC 3.67+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to version data, build reproducible pipelines and track experiments with DVC from scratch:

1. ✅ **Introduction & Fundamentals** - why Git alone is not enough, `dvc init`, the `.dvc/` folder
2. ✅ **Tracking Data & the Cache** - `dvc add`, `.dvc` files, content hashes, the cache
3. ✅ **Remotes, Push & Pull** - local remotes, `dvc push`/`pull`/`fetch`, sharing with a fresh clone
4. ✅ **Pipelines & Stages** - `dvc.yaml`, `dvc stage add`, `dvc repro`, `dvc.lock`, `dvc dag`
5. ✅ **Parameters & Reproduction** - `params.yaml`, `dvc params diff`, templating, smart re-runs
6. ✅ **Metrics & Plots** - `dvc metrics show/diff`, `dvc plots show/diff`
7. ✅ **Experiments** - `dvc exp run`, `exp show`, queues, `exp apply`/`branch`
8. ✅ **Data Versioning Across Commits** - `git checkout` + `dvc checkout`, `dvc diff`, `dvc get`, `dvc gc`
9. ✅ **End-to-End Project** - a complete versioned weather-forecast pipeline
10. ✅ **Production & Best Practices** - CI, cloud (S3) remotes, credentials, Git hooks

---

## 📖 Course Structure

### 10 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | why DVC, dvc init, .dvc folder, config | 🔰 Beginner | 30 min |
| [02_Tracking_Data_and_the_Cache.ipynb](./02_Tracking_Data_and_the_Cache.ipynb) | dvc add, .dvc files, md5, cache, directories | 🔰 Beginner | 45 min |
| [03_Remotes_Push_and_Pull.ipynb](./03_Remotes_Push_and_Pull.ipynb) | remotes, push, pull, fetch, clone | 🔰 Beginner | 45 min |
| [04_Pipelines_and_Stages.ipynb](./04_Pipelines_and_Stages.ipynb) | dvc.yaml, stages, repro, dvc.lock, dag | 🔰→🎓 | 60 min |
| [05_Parameters_and_Reproduction.ipynb](./05_Parameters_and_Reproduction.ipynb) | params.yaml, params diff, templating, repro flags | 🔰→🎓 | 45 min |
| [06_Metrics_and_Plots.ipynb](./06_Metrics_and_Plots.ipynb) | metrics show/diff, plots show/diff | 🔰→🎓 | 45 min |
| [07_Experiments.ipynb](./07_Experiments.ipynb) | exp run, exp show, queue, apply, branch | 🎓 Intermediate | 60 min |
| [08_Data_Versioning_Across_Commits.ipynb](./08_Data_Versioning_Across_Commits.ipynb) | dvc checkout, tags, dvc diff, dvc get, gc | 🎓 Intermediate | 45 min |
| [09_End_to_End_Project.ipynb](./09_End_to_End_Project.ipynb) | full pipeline, metrics, experiments, release | 🎓 Intermediate | 75 min |
| [10_Production_and_Best_Practices.ipynb](./10_Production_and_Best_Practices.ipynb) | CI, S3 remotes, credentials, hooks, checklists | 🎓 Intermediate | 45 min |

**Total Course Time:** ~8.5 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Git installed and on your `PATH`
- No GPU, cloud account or API keys needed: every "remote" is a local folder
- Basic Python and basic Git knowledge (`add`, `commit`, `checkout`)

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

Every notebook creates its **own throwaway Git + DVC project** in your system temp folder
(`tempfile.mkdtemp()`), so nothing touches this repository, and you can re-run any notebook from the top.

---

## 📁 Project Structure

```
dvc/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Tracking_Data_and_the_Cache.ipynb
├── 03_Remotes_Push_and_Pull.ipynb
├── 04_Pipelines_and_Stages.ipynb
├── 05_Parameters_and_Reproduction.ipynb
├── 06_Metrics_and_Plots.ipynb
├── 07_Experiments.ipynb
├── 08_Data_Versioning_Across_Commits.ipynb
├── 09_End_to_End_Project.ipynb
├── 10_Production_and_Best_Practices.ipynb
└── Generated during course:
    └── nothing here: each notebook works in a temp folder (printed by its Setup cell)
```

---

## 🎓 Learning Path

### For Beginners (New to DVC)

1. **Start with Notebook 01** - understand what problem DVC solves
2. **Work through 02-06** - tracking, remotes, pipelines, params and metrics
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 09** - build a complete versioned project
6. **Return to advanced sections** later

### For Intermediate Students (Have DVC experience)

1. **Skim Notebook 01** - review the repo layout and config levels
2. **Focus on Notebooks 05-10** - experiments, versioning and production
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- Why Git struggles with large data files
- `git init` + `dvc init` in a fresh project
- What lives inside `.dvc/` and `.dvcignore`
- Config levels: repo, `--local`, `--global`

### Notebook 02: Tracking Data & the Cache
- `dvc add` and the small `.dvc` pointer file
- Content hashing (MD5) and the cache layout
- Tracking whole directories, `dvc status`
- Cache link types (reflink, hardlink, symlink, copy)

### Notebook 03: Remotes, Push & Pull
- Adding a default remote that is just a folder
- `dvc push`, `dvc status --cloud`
- Recreating the data in a fresh `git clone` with `dvc pull`
- `fetch` + `checkout` vs `pull`

### Notebook 04: Pipelines & Stages
- `dvc stage add` and the `dvc.yaml` file
- `dvc repro` skips stages whose inputs did not change
- `dvc.lock` as the pipeline's receipt
- Multi-stage pipelines and `dvc dag`

### Notebook 05: Parameters & Reproduction
- `params.yaml` and parameter dependencies
- `dvc params diff` and changing one value
- `vars` and `${}` templating in `dvc.yaml`
- `repro --dry`, `--force`, `--single-item`

### Notebook 06: Metrics & Plots
- Metrics files and `dvc metrics show/diff`
- Plot files and `dvc plots show/diff`
- Top-level `plots:` definitions in `dvc.yaml`

### Notebook 07: Experiments
- `dvc exp run --set-param` without new commits
- `dvc exp show` comparison tables
- Queuing a small parameter sweep
- `exp apply`, `exp branch`, `exp remove`

### Notebook 08: Data Versioning Across Commits
- Tagging data versions with Git
- Time travel with `git checkout` + `dvc checkout`
- `dvc diff` between revisions, `dvc get` from another repo
- Cleaning the cache with `dvc gc`

### Notebook 09: End-to-End Project
- A prepare → train → evaluate pipeline on synthetic weather data
- Params, metrics, plots and a remote in one project
- Comparing experiments and releasing the best one with a tag

### Notebook 10: Production & Best Practices
- A CI job that pulls the data and fails on a stale pipeline (`dvc status --json`)
- S3 remotes, `--local` credentials and why secrets stay out of Git
- `dvc install` Git hooks and `.dvcignore`
- A team checklist

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, synthetic data, local-folder remotes

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import dvc; print(dvc.__version__)"
```

#### 2. `dvc: command not found` inside the notebook

The notebooks call `dvc` and `python` as shell commands, so the Jupyter kernel's environment must be on your `PATH`.
Start Jupyter from the activated virtual environment:

```bash
source .venv/bin/activate   # or: conda activate <env>
jupyter notebook
```

#### 3. `git commit` fails with "Please tell me who you are"

Each notebook sets a **local** `user.name` / `user.email` inside its temp project. If you copy commands into your
own project, set them there too:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

#### 4. `ERROR: failed to push data to the cloud` with an S3 remote

The S3 plugin is a separate install, and credentials must be available:

```bash
pip install "dvc[s3]"
dvc remote modify --local myremote access_key_id <KEY>
dvc remote modify --local myremote secret_access_key <SECRET>
```

#### 5. Where did my files go?

Each Setup cell prints `📁 Working in /tmp/...`. Open that folder to inspect the project. It's a temp folder, so your
OS may clean it up later.

---

## 📚 Additional Resources

- [DVC documentation](https://dvc.org/doc)
- [DVC command reference](https://dvc.org/doc/command-reference)
- [DVC user guide: pipelines](https://dvc.org/doc/user-guide/pipelines)
- [DVC user guide: experiments](https://dvc.org/doc/user-guide/experiment-management)
