# 📚 Ultralytics Notebooks - Complete Ultralytics YOLO Course

A comprehensive, hands-on course for learning **Ultralytics YOLO** with **Ultralytics 8.4+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to detect, segment, classify, track and export vision models with YOLO from scratch:

1. ✅ **Introduction & Fundamentals** - tasks, model families, your first prediction
2. ✅ **Predict & Results** - inference sources and the `Results` object
3. ✅ **Object Detection** - boxes, thresholds, filtering and counting
4. ✅ **Pose Estimation & Keypoints** - skeletons, joint angles, visibility
5. ✅ **Segmentation & Classification** - masks, polygons and top-k probabilities
6. ✅ **Dataset YAML & Label Format** - build and verify your own dataset
7. ✅ **Training Custom Models** - fine-tune on a tiny dataset in seconds
8. ✅ **Validation & Metrics** - precision, recall, mAP and per-class results
9. ✅ **Object Tracking** - follow objects across frames with stable IDs
10. ✅ **Export (ONNX) & Inference** - export once, run anywhere with ONNX Runtime
11. ✅ **Production & Best Practices** - streaming, batching, robustness, reproducibility

---

## 📖 Course Structure

### 11 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | tasks, model sizes, `YOLO()`, first predict | 🔰 Beginner | 45 min |
| [02_Predict_and_Results.ipynb](./02_Predict_and_Results.ipynb) | sources, `Results`, `Boxes`, `summary()`, `plot()` | 🔰 Beginner | 45 min |
| [03_Object_Detection.ipynb](./03_Object_Detection.ipynb) | `conf`, `iou`, `classes`, `imgsz`, counting, crops | 🔰→🎓 | 45 min |
| [04_Pose_Estimation_and_Keypoints.ipynb](./04_Pose_Estimation_and_Keypoints.ipynb) | `Keypoints`, skeleton, joint angles, visibility | 🔰→🎓 | 60 min |
| [05_Segmentation_and_Classification.ipynb](./05_Segmentation_and_Classification.ipynb) | `Masks`, polygons, areas, `Probs`, top-5 | 🔰→🎓 | 45 min |
| [06_Dataset_YAML_and_Label_Format.ipynb](./06_Dataset_YAML_and_Label_Format.ipynb) | YOLO txt labels, data YAML, synthetic dataset | 🎓 Intermediate | 60 min |
| [07_Training_Custom_Models.ipynb](./07_Training_Custom_Models.ipynb) | `model.train()`, hyperparameters, run folders | 🎓 Intermediate | 60 min |
| [08_Validation_and_Metrics.ipynb](./08_Validation_and_Metrics.ipynb) | `model.val()`, P/R, mAP50, mAP50-95, per class | 🎓 Intermediate | 45 min |
| [09_Object_Tracking.ipynb](./09_Object_Tracking.ipynb) | IoU matching, track IDs, `model.track()` | 🎓 Intermediate | 60 min |
| [10_Export_ONNX_and_Inference.ipynb](./10_Export_ONNX_and_Inference.ipynb) | `model.export()`, ONNX Runtime, pre/post-processing | 🎓 Intermediate | 60 min |
| [11_Production_and_Best_Practices.ipynb](./11_Production_and_Best_Practices.ipynb) | `stream=True`, batching, errors, settings, JSON | 🎓 Intermediate | 45 min |

**Total Course Time:** ~9.5 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- **No GPU needed** — everything runs on CPU (`device="cpu"`, `imgsz=160`, `epochs=1`)
- Internet on first run: small official weights (`yolo26n*.pt`, ~6 MB each) and the tiny
  `coco8` / `coco8-pose` datasets (<1 MB each) download into this folder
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

Open `01_Introduction_and_Fundamentals.ipynb` and work through the notebooks in order.

---

## 📁 Project Structure

```
ultralytics/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Predict_and_Results.ipynb
├── 03_Object_Detection.ipynb
├── 04_Pose_Estimation_and_Keypoints.ipynb
├── 05_Segmentation_and_Classification.ipynb
├── 06_Dataset_YAML_and_Label_Format.ipynb
├── 07_Training_Custom_Models.ipynb
├── 08_Validation_and_Metrics.ipynb
├── 09_Object_Tracking.ipynb
├── 10_Export_ONNX_and_Inference.ipynb
├── 11_Production_and_Best_Practices.ipynb
└── Generated during course:
    ├── weights/      # downloaded yolo26n*.pt and exported .onnx files
    ├── datasets/     # coco8 and coco8-pose (downloaded here, not to the global datasets dir)
    ├── outputs/      # annotated images, data YAMLs, the synthetic shapes dataset, JSON
    ├── runs/         # training / validation run folders and the MLflow database
    └── mlruns/       # MLflow artifacts (only if the mlflow integration is enabled)
```

---

## 🎓 Learning Path

### For Beginners (New to Ultralytics)

1. **Start with Notebook 01** - learn what YOLO does and run your first prediction
2. **Work through 02-05** - read every kind of `Results` output: boxes, keypoints, masks, probabilities
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebooks 06-08** - build a dataset, train on it and measure it
6. **Return to advanced sections** later

### For Intermediate Students (Have Ultralytics experience)

1. **Skim Notebook 01** - review tasks, model naming and the CPU setup
2. **Focus on Notebooks 06-11** - datasets, training, metrics, tracking, export, production
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- What YOLO is and the five tasks (detect, segment, classify, pose, OBB)
- Model naming (`yolo26n-pose.pt`) and size trade-offs
- Loading a model, `model.info()`, `model.names`
- Your first prediction on a bundled sample image

### Notebook 02: Predict & Results
- Inference sources: paths, NumPy arrays, PIL images, lists
- The `Results` object: `orig_shape`, `speed`, `names`
- `Boxes` formats: `xyxy`, `xywh`, `xywhn`, `conf`, `cls`
- `summary()`, `to_json()` and saving annotated images with `plot()`

### Notebook 03: Object Detection
- Confidence and IoU thresholds and what they trade off
- Filtering with `classes=` and `max_det=`
- Effect of `imgsz` on speed and recall
- Counting objects per class and cropping detections

### Notebook 04: Pose Estimation & Keypoints
- The 17 COCO keypoints and their names
- `Keypoints.xy`, `xyn` and `conf`
- Computing joint angles with NumPy
- Handling low-confidence (invisible) keypoints

### Notebook 05: Segmentation & Classification
- `Masks.data` vs `Masks.xy` polygons, mask areas
- Classification with `Probs.top1` / `top5`
- When to choose detect vs segment vs classify

### Notebook 06: Dataset YAML & Label Format
- The YOLO `class cx cy w h` (normalised) label format
- Pose labels with keypoints
- Writing a data YAML with an absolute `path:`
- Generating and verifying a synthetic shapes dataset

### Notebook 07: Training Custom Models
- `model.train()` with tiny CPU settings
- Fine-tuning on custom classes
- Run folders: `weights/best.pt`, `results.csv`, `args.yaml`
- Training a pose model on `coco8-pose`

### Notebook 08: Validation & Metrics
- Precision, recall, IoU, mAP50 and mAP50-95
- `model.val()` and the metrics object
- Per-class AP and the speed breakdown

### Notebook 09: Object Tracking
- Detection vs tracking, and why IDs matter
- A minimal IoU tracker with the Hungarian algorithm
- The built-in `model.track(persist=True)` trackers

### Notebook 10: Export (ONNX) & Inference
- `model.export(format="onnx")` and its arguments
- Running the ONNX file through `YOLO()` and raw ONNX Runtime
- Comparing PyTorch vs ONNX outputs and speed

### Notebook 11: Production & Best Practices
- `stream=True` generators and batching
- Validating inputs and handling bad images
- Reproducibility, settings and integrations
- Structured JSON output for downstream services

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, tiny official datasets and synthetic images

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, from a first prediction to an exported model

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import ultralytics; print(ultralytics.__version__)"
```

#### 2. Kernel crashes on the first prediction (WSL / broken GPU driver)

Some machines crash inside `torch.cuda.is_available()`. Every notebook hides the GPU
with `os.environ["CUDA_VISIBLE_DEVICES"] = ""` in its Setup cell, before the first CUDA call.
Restart the kernel and run the Setup cell first.

#### 3. Datasets download somewhere unexpected

Ultralytics downloads datasets named by a *relative* `path:` into the global `datasets_dir`
(see `yolo settings`). These notebooks download into `./datasets/` themselves and write data
YAMLs with an **absolute** `path:`, so your global settings are never touched.

#### 4. `model.track()` asks to install `lap`

The built-in trackers need the `lap` package. Install it (`pip install "lap>=0.5.12"`) to run
the `model.track()` cell in Notebook 09; the hand-written IoU tracker works without it.

#### 5. Training logs to MLflow

If `mlflow` is installed and enabled in `yolo settings`, training logs to it automatically.
Notebook 07 points `MLFLOW_TRACKING_URI` at `runs/mlflow.db` so nothing lands outside this folder.

---

## 📚 Additional Resources

- [Ultralytics documentation](https://docs.ultralytics.com/)
- [Predict mode](https://docs.ultralytics.com/modes/predict/) · [Train mode](https://docs.ultralytics.com/modes/train/) · [Export mode](https://docs.ultralytics.com/modes/export/)
- [ONNX Runtime Python API](https://onnxruntime.ai/docs/api/python/)
