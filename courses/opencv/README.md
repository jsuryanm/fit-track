# 📚 OpenCV Notebooks - Complete OpenCV Course

A comprehensive, hands-on course for learning **OpenCV** with **OpenCV 5.1+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to load, transform, analyse and write images and video with OpenCV from scratch:

1. ✅ **Introduction & Fundamentals** - images are NumPy arrays
2. ✅ **Image I/O & Color Spaces** - read, write, encode, BGR/HSV/LAB
3. ✅ **Drawing & Masks** - shapes, text, masks and blending
4. ✅ **Geometric Transforms** - resize, rotate, affine and perspective warps
5. ✅ **Filtering & Gradients** - blur, denoise, sharpen, Sobel
6. ✅ **Thresholding & Morphology** - Otsu, adaptive, open/close, components
7. ✅ **Edges & Contours** - Canny, contour features, shape detection, Hough
8. ✅ **Video I/O & Motion** - write and read video, frame differencing, background subtraction
9. ✅ **Features & Matching** - corners, ORB, matching, homography, templates
10. ✅ **End-to-End Shape Inspector** - a complete detection and reporting pipeline
11. ✅ **Production & Best Practices** - dtypes, errors, speed and testing

---

## 📖 Course Structure

### 11 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | arrays, shape, dtype, pixels, ROI, channels, matplotlib display | 🔰 Beginner | 45 min |
| [02_Image_IO_and_Color_Spaces.ipynb](./02_Image_IO_and_Color_Spaces.ipynb) | imread, imwrite, imencode, cvtColor, HSV, LAB, inRange | 🔰 Beginner | 45 min |
| [03_Drawing_and_Masks.ipynb](./03_Drawing_and_Masks.ipynb) | line, rectangle, circle, polylines, putText, bitwise ops, addWeighted | 🔰 Beginner | 45 min |
| [04_Geometric_Transforms.ipynb](./04_Geometric_Transforms.ipynb) | resize, flip, rotate, warpAffine, warpPerspective, interpolation | 🔰→🎓 | 50 min |
| [05_Filtering_and_Gradients.ipynb](./05_Filtering_and_Gradients.ipynb) | blur, GaussianBlur, medianBlur, bilateral, filter2D, Sobel | 🔰→🎓 | 50 min |
| [06_Thresholding_and_Morphology.ipynb](./06_Thresholding_and_Morphology.ipynb) | threshold, Otsu, adaptive, erode, dilate, open, close, components | 🔰→🎓 | 50 min |
| [07_Edges_and_Contours.ipynb](./07_Edges_and_Contours.ipynb) | Canny, findContours, moments, approxPolyDP, minAreaRect, Hough | 🎓 Intermediate | 60 min |
| [08_Video_IO_and_Motion.ipynb](./08_Video_IO_and_Motion.ipynb) | VideoWriter, VideoCapture, absdiff, MOG2, centroid tracking | 🎓 Intermediate | 60 min |
| [09_Features_and_Matching.ipynb](./09_Features_and_Matching.ipynb) | goodFeaturesToTrack, ORB, BFMatcher, ratio test, findHomography, matchTemplate | 🎓 Intermediate | 60 min |
| [10_End_to_End_Shape_Inspector.ipynb](./10_End_to_End_Shape_Inspector.ipynb) | full pipeline, classification, annotation, CSV report | 🎓 Intermediate | 75 min |
| [11_Production_and_Best_Practices.ipynb](./11_Production_and_Best_Practices.ipynb) | uint8 overflow, cv2.error, validation, timing, threads, tests | 🎓 Intermediate | 60 min |

**Total Course Time:** ~10 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No GPU, no webcam and no downloads needed — every image and video is drawn with OpenCV and NumPy
- Uses `opencv-python-headless`, so images are shown with **matplotlib**, never `cv2.imshow`
- Basic Python and NumPy knowledge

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
opencv/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Image_IO_and_Color_Spaces.ipynb
├── 03_Drawing_and_Masks.ipynb
├── 04_Geometric_Transforms.ipynb
├── 05_Filtering_and_Gradients.ipynb
├── 06_Thresholding_and_Morphology.ipynb
├── 07_Edges_and_Contours.ipynb
├── 08_Video_IO_and_Motion.ipynb
├── 09_Features_and_Matching.ipynb
├── 10_End_to_End_Shape_Inspector.ipynb
├── 11_Production_and_Best_Practices.ipynb
└── Generated during course:
    └── outputs/    # images, videos and CSV reports the notebooks write
```

---

## 🎓 Learning Path

### For Beginners (New to OpenCV)

1. **Start with Notebook 01** - see that an image is just a NumPy array
2. **Work through 02-06** - I/O, color, drawing, transforms, filters and thresholds
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 10** - build a shape inspector that finds, measures and labels objects
6. **Return to advanced sections** later

### For Intermediate Students (Have OpenCV experience)

1. **Skim Notebook 01** - review the BGR order and dtype rules
2. **Focus on Notebooks 07-11** - Advanced concepts
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- Images as `(height, width, channels)` NumPy arrays
- `shape`, `dtype` and value ranges
- Reading and writing pixels, regions of interest (ROI)
- Showing images with matplotlib and the BGR → RGB swap

### Notebook 02: Image I/O & Color Spaces
- `imwrite` / `imread` and read flags
- In-memory `imencode` / `imdecode` and JPEG quality
- Converting between BGR, gray, HSV and LAB
- Picking colors with `inRange` masks

### Notebook 03: Drawing & Masks
- Lines, rectangles, circles, ellipses, polygons and text
- Building binary masks
- `bitwise_and` / `or` / `not` and alpha blending with `addWeighted`

### Notebook 04: Geometric Transforms
- `resize` and interpolation choices
- `flip`, `rotate`, `getRotationMatrix2D` + `warpAffine`
- Three-point affine and four-point perspective warps ("document scanner")

### Notebook 05: Filtering & Gradients
- Box, Gaussian, median and bilateral filters on noisy images
- Custom kernels with `filter2D`, sharpening
- Sobel gradients, magnitude and direction

### Notebook 06: Thresholding & Morphology
- Fixed, Otsu and adaptive thresholds
- Erode, dilate, open, close and morphological gradient
- Counting objects with `connectedComponentsWithStats`

### Notebook 07: Edges & Contours
- Canny edge detection and its two thresholds
- `findContours`, hierarchy and contour features
- Shape detection with `approxPolyDP`, Hough lines and circles

### Notebook 08: Video I/O & Motion
- Writing synthetic video with `VideoWriter` and reading it back
- Frame differencing and MOG2 background subtraction
- Tracking a moving object's centroid over time

### Notebook 09: Features & Matching
- Shi-Tomasi corners and ORB keypoints
- Brute-force matching with the ratio test
- Homography with RANSAC and template matching

### Notebook 10: End-to-End Shape Inspector
- Generate a batch of test scenes with known answers
- Segment, find contours, classify shape and color
- Annotate images, write a CSV report and measure accuracy

### Notebook 11: Production & Best Practices
- `uint8` overflow, saturation and dtype conversions
- Validating inputs and handling `cv2.error`
- Timing, threading and vectorising, plus small tests for pipelines

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, synthetic images drawn in code

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import cv2; print(cv2.__version__)"
```

#### 2. Colors look wrong (blue and red swapped)

OpenCV stores pixels as **BGR**; matplotlib expects **RGB**. Convert before plotting:

```python
plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
```

#### 3. `cv2.imshow` crashes or does nothing

The headless package has no GUI. Use matplotlib in notebooks. If both `opencv-python` and `opencv-python-headless` are installed they clash, so keep only one:

```bash
pip uninstall -y opencv-python opencv-python-headless && pip install opencv-python-headless
```

#### 4. `cv2.imread` returns `None`

`imread` doesn't raise on a bad path; it returns `None`. Always check:

```python
img = cv2.imread(path)
if img is None:
    raise FileNotFoundError(path)
```

#### 5. `VideoWriter` produces an empty file

The frame size passed to `VideoWriter` is `(width, height)` and every frame must match it exactly, as 3-channel `uint8`. Check `writer.isOpened()` right after creating it.

---

## 📚 Additional Resources

- [OpenCV documentation](https://docs.opencv.org/)
- [OpenCV-Python tutorials](https://docs.opencv.org/5.x/d6/d00/tutorial_py_root.html)
- [opencv-python on PyPI](https://pypi.org/project/opencv-python-headless/)
