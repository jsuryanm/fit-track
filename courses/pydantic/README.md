# 📚 Pydantic Notebooks - Complete Pydantic Course

A comprehensive, hands-on course for learning **Pydantic** with **Pydantic 2.11+** and **pydantic-settings**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to turn messy, untrusted data into clean, typed Python objects from scratch:

1. ✅ **Introduction & Fundamentals** - `BaseModel`, type hints, coercion and your first `ValidationError`
2. ✅ **Models and Fields** - `Field()`, defaults, `default_factory`, optional fields, computed fields
3. ✅ **Types and Constraints** - numeric/string constraints, `Literal`, enums, dates, `Decimal`, `Annotated`
4. ✅ **Field Validators and Model Validators** - custom rules with `@field_validator` and `@model_validator`
5. ✅ **Serialization and Aliases** - `model_dump`, JSON output, aliases and custom serializers
6. ✅ **Nested Models and Generics** - models inside models, discriminated unions, `BaseModel[T]`
7. ✅ **TypeAdapter and Dataclasses** - validate any type, Pydantic dataclasses, `@validate_call`
8. ✅ **Settings with pydantic-settings** - typed config from env vars and `.env` files, secrets
9. ✅ **Project: Order Processing Pipeline** - an end-to-end validation pipeline on synthetic orders
10. ✅ **Production & Best Practices** - `ConfigDict`, strict mode, JSON Schema, performance, testing

---

## 📖 Course Structure

### 10 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | BaseModel, type coercion, ValidationError | 🔰 Beginner | 45 min |
| [02_Models_and_Fields.ipynb](./02_Models_and_Fields.ipynb) | Field(), defaults, default_factory, Optional, computed_field | 🔰 Beginner | 45 min |
| [03_Types_and_Constraints.ipynb](./03_Types_and_Constraints.ipynb) | gt/le, min_length, pattern, Literal, Enum, datetime, Decimal, Annotated | 🔰 Beginner | 45 min |
| [04_Field_and_Model_Validators.ipynb](./04_Field_and_Model_Validators.ipynb) | field_validator, model_validator, before/after/wrap, ValidationInfo | 🔰→🎓 | 60 min |
| [05_Serialization_and_Aliases.ipynb](./05_Serialization_and_Aliases.ipynb) | model_dump, model_dump_json, alias, field_serializer | 🔰→🎓 | 45 min |
| [06_Nested_Models_and_Generics.ipynb](./06_Nested_Models_and_Generics.ipynb) | nested models, collections, discriminated unions, Generic models | 🔰→🎓 | 60 min |
| [07_TypeAdapter_and_Dataclasses.ipynb](./07_TypeAdapter_and_Dataclasses.ipynb) | TypeAdapter, pydantic.dataclasses, validate_call | 🎓 Intermediate | 45 min |
| [08_Settings_with_pydantic_settings.ipynb](./08_Settings_with_pydantic_settings.ipynb) | BaseSettings, env vars, .env files, SecretStr, nested settings | 🎓 Intermediate | 45 min |
| [09_Project_Order_Processing_Pipeline.ipynb](./09_Project_Order_Processing_Pipeline.ipynb) | end-to-end project, error reports | 🎓 Intermediate | 90 min |
| [10_Production_and_Best_Practices.ipynb](./10_Production_and_Best_Practices.ipynb) | ConfigDict, strict mode, JSON Schema, performance, testing | 🎓 Intermediate | 60 min |

**Total Course Time:** ~9 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No GPU needed — everything runs on CPU with pure Python data
- Basic Python knowledge (classes, type hints)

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
pydantic/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Models_and_Fields.ipynb
├── 03_Types_and_Constraints.ipynb
├── 04_Field_and_Model_Validators.ipynb
├── 05_Serialization_and_Aliases.ipynb
├── 06_Nested_Models_and_Generics.ipynb
├── 07_TypeAdapter_and_Dataclasses.ipynb
├── 08_Settings_with_pydantic_settings.ipynb
├── 09_Project_Order_Processing_Pipeline.ipynb
├── 10_Production_and_Best_Practices.ipynb
└── Generated during course:
    └── outputs/                              # JSON exports, reports and schemas (Notebooks 05, 09, 10)
```

Notebook 08 writes its example `.env` files to a **temporary directory**, so it never touches your real environment files.

---

## 🎓 Learning Path

### For Beginners (New to Pydantic)

1. **Start with Notebook 01** - see why validation beats hand-written `if` checks
2. **Work through 02-05** - fields, types, custom validators and serialization
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 09** - build a full order-validation pipeline
6. **Return to advanced sections** later

### For Intermediate Students (Have Pydantic experience)

1. **Skim Notebook 01** - review the v2 API (`model_validate`, `model_dump`)
2. **Focus on Notebooks 04-10** - Advanced concepts
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- What Pydantic is and why runtime validation matters
- Defining a `BaseModel` with type hints
- Type coercion (`"42"` → `42`) and reading a `ValidationError`
- `model_validate`, `model_validate_json` and `model_dump`

### Notebook 02: Models and Fields
- Required vs optional fields, defaults and `default_factory`
- `Field()` with descriptions, examples and `exclude`
- `@computed_field` and `@property`
- Copying models with `model_copy(update=...)`

### Notebook 03: Types and Constraints
- Numeric (`gt`, `le`, `multiple_of`) and string (`min_length`, `pattern`) constraints
- `Literal` and `Enum` for fixed choices
- `datetime`, `date`, `Decimal`, `UUID` and URL types
- Reusable constrained types with `Annotated`

### Notebook 04: Field Validators and Model Validators
- `@field_validator` in `after` and `before` modes
- `@model_validator` for cross-field rules
- `wrap` validators, `ValidationInfo` and validation context

### Notebook 05: Serialization and Aliases
- `model_dump` / `model_dump_json` with `include`, `exclude`, `exclude_none`
- `alias`, `validation_alias`, `serialization_alias` and `alias_generator`
- `@field_serializer` and `@model_serializer`

### Notebook 06: Nested Models and Generics
- Models that contain other models, lists and dicts of models
- Reading error locations in deeply nested data
- `Union` vs discriminated unions with `Field(discriminator=...)`
- Generic `BaseModel[T]` response envelopes

### Notebook 07: TypeAdapter and Dataclasses
- `TypeAdapter` for lists, dicts and `TypedDict`
- Pydantic dataclasses vs `BaseModel`
- `@validate_call` to validate function arguments

### Notebook 08: Settings with pydantic-settings
- `BaseSettings` reading environment variables
- `env_prefix`, `.env` files and source priority
- `SecretStr` for passwords and API keys
- Nested settings with `env_nested_delimiter`

### Notebook 09: Project — Order Processing Pipeline
- Model a realistic order with customers, items and payments
- Validate a batch of synthetic orders and collect errors
- Produce a clean JSON report under `outputs/`

### Notebook 10: Production & Best Practices
- `ConfigDict` options: `extra`, `frozen`, `validate_assignment`
- Strict vs lax mode
- JSON Schema export
- Performance (`model_validate_json`, reusing `TypeAdapter`, the `model_construct` trade-off) and testing models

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
python -c "import pydantic, pydantic_settings; print(pydantic.VERSION, pydantic_settings.__version__)"
```

#### 2. `AttributeError: 'X' object has no attribute 'dict'` or `@validator` deprecation warnings

You are following a Pydantic **v1** tutorial. In v2 use the new names:

```python
model.model_dump()          # was model.dict()
Model.model_validate(data)  # was Model.parse_obj(data)
@field_validator("name")    # was @validator("name")
@model_validator(mode="after")  # was @root_validator
```

#### 3. `ImportError: BaseSettings has been moved to the pydantic-settings package`

In v2, settings live in a separate package:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict  # not from pydantic
```

#### 4. Validator raised `TypeError` and it crashed instead of producing a `ValidationError`

Only `ValueError` and `AssertionError` (and `PydanticCustomError`) are converted into validation errors. Raise `ValueError` for bad input.

#### 5. Settings ignore my environment variable

Check the **prefix** (`env_prefix="APP_"` means `APP_DEBUG`, not `DEBUG`) and remember that real environment variables **win over** `.env` file values.

---

## 📚 Additional Resources

- [Pydantic documentation](https://docs.pydantic.dev/latest/)
- [Validators concepts guide](https://docs.pydantic.dev/latest/concepts/validators/)
- [Settings management (pydantic-settings)](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Migration guide v1 → v2](https://docs.pydantic.dev/latest/migration/)
