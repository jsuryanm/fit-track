# 📚 PyTorch Notebooks - Complete PyTorch Course

A comprehensive, hands-on course for learning **PyTorch** with **PyTorch 2.4+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to build, train, save and ship neural networks with PyTorch from scratch:

1. ✅ **Introduction & Fundamentals** - what PyTorch is and your first tiny model
2. ✅ **Tensors & Operations** - shapes, dtypes, indexing, broadcasting, devices
3. ✅ **Autograd** - automatic gradients and the computation graph
4. ✅ **nn.Module & Layers** - building models from reusable blocks
5. ✅ **Datasets & DataLoaders** - feeding data in batches
6. ✅ **The Training Loop** - forward, loss, backward, step, evaluate
7. ✅ **Losses, Optimizers & Schedulers** - picking the right tools for training
8. ✅ **CNNs for Images** - convolutions on synthetic images
9. ✅ **Sequence Models** - 1D convolutions, TCNs and RNNs
10. ✅ **Saving, Loading & Checkpoints** - `state_dict`, resuming training
11. ✅ **End-to-End Project** - a complete sensor-signal classifier
12. ✅ **Production & Best Practices** - determinism, `torch.compile`, export

---

## 📖 Course Structure

### 12 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | what PyTorch is, tensors, first model | 🔰 Beginner | 45 min |
| [02_Tensors_and_Operations.ipynb](./02_Tensors_and_Operations.ipynb) | creation, dtypes, indexing, broadcasting, reshaping | 🔰 Beginner | 60 min |
| [03_Autograd.ipynb](./03_Autograd.ipynb) | requires_grad, backward, graphs, no_grad | 🔰→🎓 | 60 min |
| [04_nn_Module_and_Layers.ipynb](./04_nn_Module_and_Layers.ipynb) | nn.Module, Linear, activations, Sequential, parameters | 🔰→🎓 | 60 min |
| [05_Datasets_and_DataLoaders.ipynb](./05_Datasets_and_DataLoaders.ipynb) | Dataset, TensorDataset, DataLoader, splits, collate | 🔰→🎓 | 45 min |
| [06_The_Training_Loop.ipynb](./06_The_Training_Loop.ipynb) | train/eval modes, metrics, early stopping | 🔰→🎓 | 60 min |
| [07_Losses_Optimizers_and_Schedulers.ipynb](./07_Losses_Optimizers_and_Schedulers.ipynb) | MSE, cross-entropy, SGD, Adam, LR schedules, clipping | 🎓 Intermediate | 60 min |
| [08_CNNs_for_Images.ipynb](./08_CNNs_for_Images.ipynb) | Conv2d, pooling, BatchNorm, shape tracing | 🎓 Intermediate | 60 min |
| [09_Sequence_Models.ipynb](./09_Sequence_Models.ipynb) | Conv1d, dilated TCN, RNN/GRU/LSTM | 🎓 Intermediate | 60 min |
| [10_Saving_Loading_and_Checkpoints.ipynb](./10_Saving_Loading_and_Checkpoints.ipynb) | state_dict, checkpoints, resuming, map_location | 🎓 Intermediate | 45 min |
| [11_End_to_End_Project.ipynb](./11_End_to_End_Project.ipynb) | data → model → train → evaluate → save → predict | 🎓 Intermediate | 90 min |
| [12_Production_and_Best_Practices.ipynb](./12_Production_and_Best_Practices.ipynb) | determinism, inference mode, torch.compile, torch.export | 🎓 Intermediate | 60 min |

**Total Course Time:** ~12 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No GPU needed — everything runs on CPU with tiny models and synthetic tensors
- Basic Python knowledge (NumPy helps but is not required)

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
pytorch/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Tensors_and_Operations.ipynb
├── 03_Autograd.ipynb
├── 04_nn_Module_and_Layers.ipynb
├── 05_Datasets_and_DataLoaders.ipynb
├── 06_The_Training_Loop.ipynb
├── 07_Losses_Optimizers_and_Schedulers.ipynb
├── 08_CNNs_for_Images.ipynb
├── 09_Sequence_Models.ipynb
├── 10_Saving_Loading_and_Checkpoints.ipynb
├── 11_End_to_End_Project.ipynb
├── 12_Production_and_Best_Practices.ipynb
└── Generated during course:
    └── outputs/                              # *.pt weights and checkpoints (NB 10-12)
```

---

## 🎓 Learning Path

### For Beginners (New to PyTorch)

1. **Start with Notebook 01** - see the whole workflow once before the details
2. **Work through 02-06** - tensors, gradients, modules, data and the training loop
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 11** - build a full classifier end to end
6. **Return to advanced sections** later

### For Intermediate Students (Have PyTorch experience)

1. **Skim Notebook 01** - review the tensor → model → loss → step cycle
2. **Focus on Notebooks 07-12** - Advanced concepts
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- What PyTorch is and why it is "NumPy with gradients"
- Creating your first tensors
- Fitting a line with gradient descent in a few lines
- The 5-step training recipe you will use all course long

### Notebook 02: Tensors & Operations
- Creating tensors: `zeros`, `arange`, `rand`, `from_numpy`
- dtypes, devices and conversions
- Indexing, slicing, masking
- Broadcasting rules and reshaping (`view`, `reshape`, `permute`)

### Notebook 03: Autograd
- `requires_grad` and `.backward()`
- The dynamic computation graph and `grad_fn`
- Gradient accumulation and `zero_grad`
- `torch.no_grad`, `detach` and checking gradients numerically

### Notebook 04: nn.Module & Layers
- Writing a custom `nn.Module`
- `Linear`, activations, `Dropout`, `Sequential`, `ModuleList`
- Inspecting and counting parameters
- Weight initialisation and `train()` / `eval()` modes

### Notebook 05: Datasets & DataLoaders
- A custom `Dataset` with `__len__` / `__getitem__`
- `TensorDataset` and `random_split`
- Batching, shuffling and custom `collate_fn`
- Reproducible shuffling with a `Generator`

### Notebook 06: The Training Loop
- A clean `train_one_epoch` / `evaluate` pair
- Tracking loss and accuracy
- Validation and early stopping
- Common loop bugs and how to spot them

### Notebook 07: Losses, Optimizers & Schedulers
- Regression vs classification losses (and logits!)
- SGD, momentum, Adam, AdamW compared
- Learning-rate schedulers and warmup
- Gradient clipping and weight decay

### Notebook 08: CNNs for Images
- `Conv2d`, padding, stride and output shapes
- Pooling and `BatchNorm2d`
- A small CNN on synthetic shape images
- Global average pooling

### Notebook 09: Sequence Models
- `Conv1d` on (batch, channels, time) signals
- Dilated causal convolutions (TCN) and receptive field
- `RNN`, `GRU`, `LSTM` and `batch_first`
- Variable-length sequences with padding and packing

### Notebook 10: Saving, Loading & Checkpoints
- `state_dict` vs pickling the whole model
- Full training checkpoints (model + optimizer + epoch)
- Resuming training exactly
- `map_location`, `weights_only` and safe loading

### Notebook 11: End-to-End Project
- Synthetic sensor signals with three activity classes
- Dataset, splits and normalisation
- A small 1D-CNN, training with validation and best-checkpoint saving
- Confusion matrix and a `predict()` function

### Notebook 12: Production & Best Practices
- Seeds and deterministic algorithms
- `torch.inference_mode` and threading on CPU
- `torch.compile` and when it helps
- `torch.export` and pointers to ONNX / other runtimes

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
python -c "import torch; print(torch.__version__)"
```

#### 2. `RuntimeError: mat1 and mat2 shapes cannot be multiplied`

A layer received a tensor with the wrong last dimension. Print shapes as data flows through the model:

```python
x = torch.randn(4, 10)
print(x.shape)          # torch.Size([4, 10])
print(layer.in_features) # must equal x.shape[-1]
```

#### 3. Loss does not go down

Usually a missing `optimizer.zero_grad()`, a learning rate that is far too high or low, or softmax applied
before `nn.CrossEntropyLoss` (it expects raw logits).

#### 4. `torch.load` fails with "Weights only load failed"

Recent PyTorch loads with `weights_only=True` by default. Save plain `state_dict`s and Python
primitives, or pass `weights_only=False` only for files you trust.

#### 5. Notebook 12 says "Run Notebook 11 first"

It reuses the model Notebook 11 saved under `outputs/`. Run Notebook 11 once, then re-run the cell
(Notebook 12 still works without it, using an untrained model).

---

## 📚 Additional Resources

- [PyTorch documentation](https://pytorch.org/docs/stable/index.html)
- [PyTorch tutorials](https://pytorch.org/tutorials/)
- [torch.compile tutorial](https://pytorch.org/tutorials/intermediate/torch_compile_tutorial.html)
- [torch.export documentation](https://pytorch.org/docs/stable/export.html)
