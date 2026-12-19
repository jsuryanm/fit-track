# Series README template

Every series folder (`notebooks/<framework>/README.md`) uses these sections in this order. Fill the placeholders `<…>`, keep the emoji headings. The tone is friendly, with plenty of bold text. Keep it scannable.

````markdown
# 📚 <Framework> Notebooks - Complete <Framework> Course

A comprehensive, hands-on course for learning **<Framework>** with **<Framework> <version>+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to <one-line outcome> from scratch:

1. ✅ **<Topic of NB01>** - <short phrase>
2. ✅ **<Topic of NB02>** - <short phrase>
…one line per notebook…

---

## 📖 Course Structure

### <N> Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_<Title>.ipynb](./01_<Title>.ipynb) | <keywords, comma separated> | 🔰 Beginner | 45 min |
| … | … | 🔰→🎓 | 45 min |
| … | … | 🎓 Intermediate | 60 min |

**Total Course Time:** ~<sum> hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- <anything else, e.g. "No GPU needed — everything runs on CPU">
- Basic Python knowledge

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Start Jupyter

```bash
jupyter notebook
```

### 3. Begin with Notebook 01

Open `01_<Title>.ipynb` and work through the notebooks in order.

---

## 📁 Project Structure

```
<framework>/
├── 01_<Title>.ipynb    # Start here!
├── 02_<Title>.ipynb
…
└── Generated during course:
    └── <dirs/files the notebooks create>
```

---

## 🎓 Learning Path

### For Beginners (New to <Framework>)

1. **Start with Notebook 01** - <why>
2. **Work through 02-0X** - <what>
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook <capstone>** - <build what>
6. **Return to advanced sections** later

### For Intermediate Students (Have <Framework> experience)

1. **Skim Notebook 01** - <review what>
2. **Focus on Notebooks 0X-NN** - Advanced concepts
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: <Title>
- <3-5 bullets of what is covered>

…one block per notebook…

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, synthetic or built-in data

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import <module>; print(<module>.__version__)"
```

#### 2. <framework-specific issue learners actually hit>

<fix, with a code block>

…3-5 issues total…

---

## 📚 Additional Resources

- [<Framework> documentation](<url>)
- <1-3 more official links>
````

For a script series (FastAPI), swap "Notebooks" for "Lessons", write the links as `NN_<name>.py`, and make Quick Start step 2 `python 01_<name>.py`.
