# 📚 ONNX Notebooks - Complete ONNX Course

A comprehensive, hands-on course for learning **ONNX** and **ONNX Runtime** with **ONNX 1.23+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to take a model out of its training framework and run it anywhere, from scratch:

1. ✅ **Introduction & Fundamentals** - what ONNX is and your first export → inference round trip
2. ✅ **The ONNX Graph Format** - protobufs, nodes, initializers, opsets and domains
3. ✅ **Building Graphs with onnx.helper** - hand-crafting models without any training framework
4. ✅ **Exporting from PyTorch** - `torch.onnx.export`, both exporter paths, dynamic axes
5. ✅ **Inference with ONNX Runtime** - `InferenceSession`, providers, session options, batching
6. ✅ **Validating Outputs** - comparing ONNX Runtime against PyTorch with sensible tolerances
7. ✅ **Graph Inspection & Shape Inference** - walking graphs, inferring shapes, editing models
8. ✅ **Optimization & Quantization** - graph optimization levels, dynamic and static INT8
9. ✅ **End-to-End Project** - train, export, validate, quantize and serve a sensor classifier
10. ✅ **Production & Best Practices** - versioning, metadata, threading, input validation, checklists

---

## 📖 Course Structure

### 10 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | ONNX, ONNX Runtime, first export, first inference | 🔰 Beginner | 45 min |
| [02_ONNX_Graph_Format.ipynb](./02_ONNX_Graph_Format.ipynb) | ModelProto, GraphProto, NodeProto, initializers, opsets | 🔰 Beginner | 45 min |
| [03_Building_Graphs_with_Helper.ipynb](./03_Building_Graphs_with_Helper.ipynb) | onnx.helper, numpy_helper, checker, ReferenceEvaluator | 🔰→🎓 | 50 min |
| [04_Exporting_from_PyTorch.ipynb](./04_Exporting_from_PyTorch.ipynb) | torch.onnx.export, dynamo vs TorchScript, dynamic axes | 🔰→🎓 | 60 min |
| [05_Inference_with_ONNX_Runtime.ipynb](./05_Inference_with_ONNX_Runtime.ipynb) | InferenceSession, providers, SessionOptions, run options | 🔰→🎓 | 50 min |
| [06_Validating_Outputs.ipynb](./06_Validating_Outputs.ipynb) | allclose, tolerances, edge-case inputs, parity tests | 🎓 Intermediate | 50 min |
| [07_Graph_Inspection_and_Shape_Inference.ipynb](./07_Graph_Inspection_and_Shape_Inference.ipynb) | graph walking, shape inference, editing, sub-models | 🎓 Intermediate | 60 min |
| [08_Optimization_and_Quantization.ipynb](./08_Optimization_and_Quantization.ipynb) | optimization levels, quantize_dynamic, quantize_static | 🎓 Intermediate | 60 min |
| [09_End_to_End_Project.ipynb](./09_End_to_End_Project.ipynb) | train → export → validate → quantize → predict | 🎓 Intermediate | 75 min |
| [10_Production_Best_Practices.ipynb](./10_Production_Best_Practices.ipynb) | metadata, versioning, threads, warm-up, input checks | 🎓 Intermediate | 60 min |

**Total Course Time:** ~9 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No GPU needed — everything runs on CPU with `CPUExecutionProvider`
- `onnxscript` installed: `torch.onnx.export(..., dynamo=True)` needs it (`pip install onnxscript`)
- Basic Python and a little PyTorch (`nn.Module`, tensors)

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
Each notebook exports its own tiny PyTorch model, so you can also open any one on its own.

---

## 📁 Project Structure

```
onnx/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_ONNX_Graph_Format.ipynb
├── 03_Building_Graphs_with_Helper.ipynb
├── 04_Exporting_from_PyTorch.ipynb
├── 05_Inference_with_ONNX_Runtime.ipynb
├── 06_Validating_Outputs.ipynb
├── 07_Graph_Inspection_and_Shape_Inference.ipynb
├── 08_Optimization_and_Quantization.ipynb
├── 09_End_to_End_Project.ipynb
├── 10_Production_Best_Practices.ipynb
├── README.md
└── Generated during course:
    └── outputs/          # every .onnx file the notebooks export (gitignored)
```

---

## 🎓 Learning Path

### For Beginners (New to ONNX)

1. **Start with Notebook 01** - see the whole export → inference loop in a few cells
2. **Work through 02-05** - understand what is inside a `.onnx` file and how to run it
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 09** - build a full train → deploy pipeline
6. **Return to advanced sections** later

### For Intermediate Students (Have ONNX experience)

1. **Skim Notebook 01** - review the round trip and the version printout
2. **Focus on Notebooks 04-10** - exporter quirks, validation, graph surgery, quantization, production
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- Why an open model format exists
- Export a tiny PyTorch model, load it, check it
- Run it with ONNX Runtime and compare to PyTorch

### Notebook 02: The ONNX Graph Format
- The protobuf hierarchy: Model → Graph → Node / Initializer / ValueInfo
- Data types, `dim_value` vs `dim_param`
- Opsets, domains and the version converter

### Notebook 03: Building Graphs with onnx.helper
- `make_node`, `make_graph`, `make_model`, `make_tensor_value_info`
- Weights with `numpy_helper`
- Validate with `onnx.checker` and run with `onnx.reference.ReferenceEvaluator`

### Notebook 04: Exporting from PyTorch
- `torch.onnx.export(..., dynamo=True)` → `ONNXProgram.save()`; why `dynamo=False` (TorchScript) is deprecated
- Input/output names and `dynamic_shapes` (and the size-1 trap)
- Export pitfalls: train mode, data-dependent control flow and `torch.cond`

### Notebook 05: Inference with ONNX Runtime
- `InferenceSession`, inputs/outputs metadata, `run()`
- Execution providers and `SessionOptions`
- Batching and a simple latency benchmark

### Notebook 06: Validating Outputs
- `np.testing.assert_allclose`, `rtol` / `atol`
- Testing many shapes and edge-case inputs
- A reusable parity-check function

### Notebook 07: Graph Inspection & Shape Inference
- Walking nodes, counting ops, reading weights
- `onnx.shape_inference.infer_shapes`
- Renaming inputs, adding outputs, extracting sub-models

### Notebook 08: Optimization & Quantization
- Basic / extended / all optimization levels
- Dynamic INT8 quantization of a linear model
- Static QDQ quantization with a calibration reader, size/speed/accuracy trade-offs

### Notebook 09: End-to-End Project
- Train a small sensor-reading classifier on synthetic data
- Export, validate, quantize and benchmark it
- Wrap it in a small predictor class

### Notebook 10: Production & Best Practices
- Model metadata and versioning
- Thread settings, warm-up, session reuse
- Input validation and a deployment checklist

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, synthetic data and tiny models

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import onnx, onnxruntime; print(onnx.__version__, onnxruntime.__version__)"
```

#### 2. `ModuleNotFoundError: No module named 'onnxscript'` from `torch.onnx.export`

Since PyTorch 2.9 the default exporter is the `dynamo=True` one, and it needs `onnxscript`.
Install it: `pip install onnxscript`. Don't switch to `dynamo=False`: that TorchScript path is deprecated.

#### 3. `Constraints violated (batch)!` when exporting

You marked an axis dynamic but the example input has size 1 on it. Use an example batch of 2 or more
(see Notebook 04).

#### 4. `INVALID_ARGUMENT : Got invalid dimensions for input`

The model was exported with a fixed batch size. Re-export with `dynamic_shapes=({0: "batch"},)`
(see Notebook 04), or feed exactly the shape printed by `session.get_inputs()[0].shape`.

#### 5. `No Adapter From Version $14 for Relu` from the version converter

The version converter cannot always go *down* in opset. Re-export at the opset you need instead.

---

## 📚 Additional Resources

- [ONNX documentation](https://onnx.ai/onnx/)
- [ONNX operator reference](https://onnx.ai/onnx/operators/)
- [ONNX Runtime documentation](https://onnxruntime.ai/docs/)
- [PyTorch ONNX export](https://pytorch.org/docs/stable/onnx.html)
