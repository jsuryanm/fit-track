# Compare RTMPose with YOLO26-pose on the same Scorer

RTMPose-s, with the RTMDet-nano person detector, is evaluated beside YOLO26n-pose as a second pose model. ADR 0002 rejected benchmarking both to avoid doubling the training work in v1. That changed because two team members now each present one model, and because the comparison starts with published weights, which needs no training. YOLO26n-pose stays the production model; this ADR does not replace ADR 0002.

Only the pose model changes between runs. Both plug in through `PoseEstimator`, so clips, Scorer and Scoring Rulebook are identical. `configs/compare.yaml` lists the models and `ippt.eval.compare` measures them.

## Considered Options

- **MediaPipe Pose**: rejected as the main comparison; it has a ready-made web runtime but no practical way to fine-tune it on floor-level frames.
- **RTMPose with a YOLOX detector** (the `rtmlib` default): rejected; YOLOX is a YOLO-family model, which blurs the comparison.

## Consequences

- RTMPose is top-down: its speed and size always include the detector.
- Its keypoint confidence is a raw SimCC peak, on a different scale from YOLO's. `min_conf` is therefore set per model, and tuned on validation clips only.
- Both models use the same Rep Segmenter settings, which were chosen with YOLO in mind. Report that, or tune both on the same validation clips.
- Python only. Using RTMPose in the browser needs a TypeScript decoder and two model downloads.
