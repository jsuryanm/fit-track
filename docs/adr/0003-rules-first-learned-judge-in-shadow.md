# Rules judge No-count Reasons in production; a learned judge replaces them only after beating them in shadow mode

No public dataset labels Reps against ELISS criteria, so No-count Reasons are decided by explicit rules on keypoint measurements (thresholds in `configs/rulebook.yaml`). Once own Fault Recordings labelled by two Raters exist (v1.1), a learned multi-label classifier runs in shadow mode alongside the rules: its results are logged, never shown. It replaces the rules for one No-count Reason at a time, and only where it beats the rules on F1 for that reason on the Rater-labelled test set without lowering agreement on any other reason. This keeps every shown No-count explainable and stops a model trained on little data from silently making scoring worse.

## Considered Options

- **Learned judge only**: rejected; needs labelled data that doesn't exist publicly, and its outputs are harder to explain to users.
- **Rules only, forever**: rejected; fixed thresholds miss borderline cases a model can learn from Rater labels.
- **Train a classifier on rule-generated labels**: rejected; it can only copy the rules, mistakes included.
