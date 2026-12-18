# Script-lesson template (for series taught as `.py` files, e.g. FastAPI)

A script lesson is a notebook in disguise. It has the same sections in the same order. The markdown cells become one module docstring plus a `# ===` banner comment for each section. The output a code cell would have shown becomes the prints that `main()` makes when it runs.

File name: `NN_snake_case_title.py`. It runs with `python NN_….py`, needs no server, and exits 0.

## Layout (in this order)

1. **Module docstring:** the notebook's first cell, almost word for word:
   ```
   """
   # <emoji> Lesson NN: <Topic>

   **<Framework> <ver>+ | Mixed Level Class**

   Run it:   python NN_<name>.py

   ---

   ## 🎯 Learning Objectives
   By the end of this lesson, you will:
   1. … (5-6 items, **key term** in bold)

   ---

   ## 📖 Table of Contents
   1. <Section> … N. Summary & Exercises
   """
   ```
2. **Imports**, then the shared objects, such as `app = FastAPI(title="Lesson NN: <Topic>")`.
3. **One block per section:**
   ```python
   # =============================================================================
   # 2. Path Parameters 📍
   # =============================================================================
   # 🔰 BEGINNER: <analogy + how it works, same voice as notebook markdown>
   #
   # ❌ BAD:  …
   # ✅ GOOD: …
   #
   # 🎓 INTERMEDIATE: <trade-offs/internals>

   @app.get("/items/{item_id}")
   def read_item(item_id: int):  # int → FastAPI converts and validates "42" → 42
       return {"item_id": item_id}


   def demo_path_parameters(client: TestClient) -> None:
       print("\n📍 2. Path Parameters")
       show(client, "/items/42")
       print("💡 The path segment arrived as an int, not a string.")
   ```
   Each section has a `demo_<section>(client)` function that plays the role of the notebook's code cell.
4. **Comparison & Best Practices:** a banner plus a comment table (`# | Option | Use when |`).
5. **Summary & Exercises:** a banner plus comment blocks `# 🎉 What You Learned`, `# 💡 Practice Exercises` (🔰 / 🎓 lists) and `# 📚 Next: Lesson NN+1 - <Topic>!`.
6. **Runner:**
   ```python
   def main() -> None:
       client = TestClient(app)
       print("✅ Lesson NN ready\n")
       demo_path_parameters(client)
       …
       print("\n🎉 Lesson complete!")


   if __name__ == "__main__":
       main()
   ```

## Rules

- Self-contained. No running server and no secrets in code. Use `TestClient` (needs `httpx`). Lessons that need a database use Postgres through `DATABASE_URL`, following "Database lessons" in SKILL.md (one schema per lesson, dropped at the end). Never SQLite.
- Keep a small `show(client, method, url, **kw)` helper at the top of each script, copied rather than imported, so every lesson stands alone. It prints `✅`/`❌`, the status code and the JSON.
- Aim for 200–400 lines. Every demo prints something a learner can compare with the code.
- The code must pass the repo's ruff config (line length 110, import sorting).
