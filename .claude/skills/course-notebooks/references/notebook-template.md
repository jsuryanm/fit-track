# Notebook template

The house style copies https://github.com/sourangshupal/simple-rag-langchain (notebooks 01–07). Write each notebook as a **percent-format `.py` source**, then convert it with `scripts/py_to_ipynb.py`:

- `# %% [markdown]` starts a markdown cell. Every line in it starts with `# ` (or is a bare `#` for a blank line).
- `# %%` starts a code cell.

## Cell sequence (in this order)

| # | Cell | Contents |
|---|------|----------|
| 1 | md | `# <emoji> Notebook NN: <Topic>`, a blank line, `**<Framework> <ver>+ \| Mixed Level Class**`, `---`, `## 🎯 Learning Objectives` ("By the end of this notebook, you will:" plus 5–6 numbered items with the **key term** in bold), `---`, `## 📖 Table of Contents` (numbered `[Title](#anchor)` links, the last one Summary & Exercises), `---` |
| 2 | code | `# Setup`: imports, a seed if randomness is used, `print("✅ Environment ready")` (optionally followed by a version print) |
| 3… | md, code, md, code … | One block per TOC entry. A section's first md cell starts `<a id="anchor"></a>` then `## N. Title <emoji>`. Inside it come `### 🔰 BEGINNER: …`, `### 🎓 INTERMEDIATE: …` or `### 🎓 ADVANCED: …` sub-blocks, each followed by the code cell that shows it. |
| n-1 | md | `## N. Comparison & Best Practices 🌟`: a markdown table that compares the options taught, then `### 🎓 Best Practices` as a numbered list |
| n | md | `## N+1. Summary & Exercises 📝`, `### 🎉 What You Learned` (✅ bullets), `### 💡 Practice Exercises` with `#### 🔰 Beginner` / `#### 🎓 Intermediate` numbered lists, `---`, `### 📚 Next: Notebook NN+1 - <Topic>!` plus one sentence. The last notebook of a series ends with `### 🎓 Course Complete!` instead. |

Aim for 16–30 cells, with about as many markdown cells as code cells.

## Markdown voice

- **🔰 BEGINNER** blocks explain with an everyday analogy ("Imagine you have a 200-page book…"), then a **Problem:** / **Solution:** pair or a numbered "How it works" list.
- Show pitfalls with fenced ❌ BAD / ✅ GOOD blocks, or "Before (Old Way - Messy!)" / "With X (New Way - Clean!)".
- **🎓 INTERMEDIATE** blocks name trade-offs, internals and performance. **🎓 ADVANCED** covers production concerns: error handling, scale, persistence.
- Use bold text on the key terms, short paragraphs, and an emoji on each `##` heading.

## Code voice

- Start each code cell with a `# Short title` comment line. Put inline comments on every non-obvious argument (`chunk_size=1000,  # Maximum chunk size in characters`).
- Prints are the teaching output. Prefix them with emoji (📄 📊 🔍 ✂️ 💡 ⚠️ ✅ ❌) and use f-strings with labels. End a demo with a `💡` takeaway print.
- The code must be self-contained and run on CPU. Use synthetic or built-in data, no API keys, no network unless the series notes allow it. Use small sizes so each cell takes seconds.
- Guard files from earlier notebooks: `if Path(p).exists(): … else: print("⚠️ Run Notebook 0X first")`.
- Write temp and generated artefacts under a folder the README lists (e.g. `outputs/`), never outside the series folder.
- Do not save outputs. The converter writes empty `outputs`.

## Complete example (stdlib `json`, so it doesn't overlap any real series)

```python
# %% [markdown]
# # 🧾 Notebook 02: Reading and Writing JSON
#
# **Python 3.12+ | Mixed Level Class**
#
# ---
#
# ## 🎯 Learning Objectives
#
# By the end of this notebook, you will:
# 1. Understand **what JSON is** and how it maps to Python types
# 2. **Serialize** Python objects with `json.dumps` / `json.dump`
# 3. **Parse** JSON text with `json.loads` / `json.load`
# 4. Handle **non-serializable types** with custom encoders
# 5. Choose the right **formatting options** for humans vs machines
#
# ---
#
# ## 📖 Table of Contents
#
# 1. [What is JSON?](#what-is-json)
# 2. [Serializing Python Objects](#serializing)
# 3. [Parsing JSON](#parsing)
# 4. [Custom Encoders](#custom-encoders)
# 5. [Comparison & Best Practices](#comparison)
# 6. [Summary & Exercises](#summary)
#
# ---

# %%
# Setup
import json
from datetime import date
from pathlib import Path

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

print("✅ Environment ready")

# %% [markdown]
# <a id="what-is-json"></a>
# ## 1. What is JSON? 🤔
#
# ### 🔰 BEGINNER EXPLANATION
#
# Imagine sending a shopping list to a friend who speaks a different language. You both agree on a
# **shared format**: one item per line, quantity first. JSON is that shared format for programs.
#
# | JSON | Python |
# |------|--------|
# | object `{}` | `dict` |
# | array `[]` | `list` |
# | string | `str` |
# | number | `int` / `float` |
# | `true` / `false` / `null` | `True` / `False` / `None` |

# %%
# JSON types vs Python types
text = '{"name": "Ada", "age": 36, "languages": ["en", "fr"], "retired": false, "pet": null}'
data = json.loads(text)

for key, value in data.items():
    print(f"🔍 {key:10} → {type(value).__name__:5} {value!r}")

# %% [markdown]
# <a id="serializing"></a>
# ## 2. Serializing Python Objects 📤
#
# ### 🔰 BEGINNER: `dumps` vs `dump`
#
# - `json.dumps(obj)` → returns a **string** (the "s" means string)
# - `json.dump(obj, file)` → writes straight to a **file**

# %%
# Serialize to a string and to a file
profile = {"name": "Ada", "skills": ["math", "engines"], "active": True}

as_text = json.dumps(profile)
print(f"📄 String: {as_text}")

path = OUT / "profile.json"
with path.open("w") as f:
    json.dump(profile, f, indent=2)  # indent=2 → human-readable
print(f"💾 Wrote {path} ({path.stat().st_size} bytes)")

# %% [markdown]
# ### 🎓 INTERMEDIATE: Formatting Options
#
# ```
# ❌ BAD (for config files humans edit):
# {"b":1,"a":2}
#
# ✅ GOOD:
# {
#   "a": 2,
#   "b": 1
# }
# ```

# %%
# Compare formatting options
obj = {"b": 1, "a": 2, "city": "Zürich"}

print("Compact     :", json.dumps(obj, separators=(",", ":")))  # smallest payload
print("Sorted      :", json.dumps(obj, sort_keys=True))  # stable diffs
print("Unicode kept:", json.dumps(obj, ensure_ascii=False))  # no \u escapes
print("\n💡 Machines: compact. Humans: indent + sort_keys.")

# %% [markdown]
# <a id="parsing"></a>
# ## 3. Parsing JSON 📥
#
# ### 🔰 BEGINNER
#
# Parsing is the reverse trip: text in, Python objects out. Bad input raises `json.JSONDecodeError`.

# %%
# Parse valid and invalid JSON
for raw in ['{"ok": true}', "{'ok': true}"]:  # second uses single quotes → invalid
    try:
        print(f"✅ Parsed: {json.loads(raw)}")
    except json.JSONDecodeError as err:
        print(f"❌ {raw!r} → {err.msg} at position {err.pos}")

# %% [markdown]
# <a id="custom-encoders"></a>
# ## 4. Custom Encoders 🔧
#
# ### 🎓 INTERMEDIATE: Types JSON Doesn't Know
#
# `date`, `set` and your own classes are not JSON types. Pass `default=` to teach the encoder.

# %%
# Encode dates and sets
def to_jsonable(value):
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}")


event = {"day": date(2025, 1, 31), "tags": {"python", "json"}}
print(f"📄 {json.dumps(event, default=to_jsonable)}")

# %% [markdown]
# <a id="comparison"></a>
# ## 5. Comparison & Best Practices 🌟
#
# | Function | Input | Output | Use when |
# |----------|-------|--------|----------|
# | `dumps` | object | str | sending over a network |
# | `dump` | object, file | file | saving to disk |
# | `loads` | str | object | parsing a response |
# | `load` | file | object | reading a config |
#
# ### 🎓 Best Practices
#
# 1. Always catch `JSONDecodeError` on input you don't control
# 2. Use `indent` + `sort_keys` for files humans read
# 3. Keep `default=` functions small and raise `TypeError` for unknown types

# %% [markdown]
# <a id="summary"></a>
# ## 6. Summary & Exercises 📝
#
# ### 🎉 What You Learned
#
# - ✅ How JSON types map to Python types
# - ✅ `dumps`/`dump` and `loads`/`load`
# - ✅ Formatting for humans vs machines
# - ✅ Custom encoders for dates and sets
#
# ### 💡 Practice Exercises
#
# #### 🔰 Beginner
# 1. Save a list of three dicts to `outputs/people.json` and load it back
# 2. Make `json.loads` fail on purpose three different ways
#
# #### 🎓 Intermediate
# 1. Write an `object_hook` that turns ISO date strings back into `date`
# 2. Measure the size difference between compact and indented output for 1,000 records
#
# ---
#
# ### 📚 Next: Notebook 03 - JSON Schema Validation!
#
# Learn how to check that JSON has the shape you expect before you trust it.
```

The example is shorter than a real notebook. Real notebooks have 4–8 taught sections and 16–30 cells.
