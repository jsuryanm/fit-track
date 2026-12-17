# Fine-tune and ship Ultralytics YOLO26-pose, accepting AGPL-3.0

The pose model is Ultralytics YOLO26-pose (nano size for the browser), fine-tuned on floor-level push-up and sit-up frames and exported to ONNX for ONNX Runtime Web. It was chosen over RTMPose (Apache-2.0) for its one-stage design (no separate person detector to ship), its simple training and export API, and how often YOLO appears in computer vision job descriptions. Ultralytics models are AGPL-3.0, so the whole application, including the web client that runs the model, must be published as open source under a compatible licence; any commercial use later needs an Ultralytics Enterprise licence or a switch to a permissively licensed model.

## Considered Options

- **RTMPose via MMPose**: Apache-2.0 and strong on mobile, but needs a separate detector and a heavier config system.
- **Benchmark both**: rejected to avoid doubling the training work in v1.
