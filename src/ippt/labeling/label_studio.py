"""Label Studio JSON: pre-annotate keypoints with teacher predictions, read corrected labels back."""

from dataclasses import dataclass

import numpy as np

from ippt.common.keypoints import Detection

KP_NAMES = [
    "nose", "left_eye", "right_eye", "left_ear", "right_ear", "left_shoulder", "right_shoulder",
    "left_elbow", "right_elbow", "left_wrist", "right_wrist", "left_hip", "right_hip",
    "left_knee", "right_knee", "left_ankle", "right_ankle",
]  # fmt: skip


@dataclass
class RepLabel:
    start: int
    end: int
    result: str  # "valid" | "no_count" | "unclear"
    reasons: list[str]


def tasks_with_predictions(detections: dict[str, list[Detection]], width: float, height: float) -> list[dict]:
    """Import tasks: one per image, pre-filled with the largest person's keypoints."""
    tasks = []
    for image, dets in detections.items():
        task: dict = {"data": {"image": image}}
        if dets:
            subject = max(dets, key=lambda d: d.area)
            result = [
                {
                    "id": f"kp{i}",
                    "type": "keypointlabels",
                    "from_name": "kp",
                    "to_name": "image",
                    "original_width": width,
                    "original_height": height,
                    "value": {
                        "x": float(x / width * 100),
                        "y": float(y / height * 100),
                        "width": 0.5,
                        "keypointlabels": [KP_NAMES[i]],
                    },
                }
                for i, (x, y, c) in enumerate(subject.keypoints)
                if c > 0
            ]
            task["predictions"] = [{"model_version": "teacher", "result": result}]
        tasks.append(task)
    return tasks


def keypoints_from_export(export: list[dict]) -> dict[str, np.ndarray]:
    """Corrected keypoints per image as [17, 3] (x, y, 1 = labelled by a person, 0 = missing)."""
    out = {}
    for task in export:
        if not task.get("annotations"):
            continue
        kp = np.zeros((17, 3))
        for r in task["annotations"][0]["result"]:
            if r["type"] != "keypointlabels":
                continue
            i = KP_NAMES.index(r["value"]["keypointlabels"][0])
            kp[i] = (
                r["value"]["x"] * r["original_width"] / 100,
                r["value"]["y"] * r["original_height"] / 100,
                1,
            )
        out[task["data"]["image"]] = kp
    return out


def rep_labels_from_export(export: list[dict]) -> dict[str, list[RepLabel]]:
    """Rep labels per video from timeline ranges; label text is `valid` or `no_count:P1,P3`."""
    out = {}
    for task in export:
        if not task.get("annotations"):
            continue
        reps = []
        for r in task["annotations"][0]["result"]:
            if r["type"] != "timelinelabels":
                continue
            result, _, codes = r["value"]["timelinelabels"][0].partition(":")
            for rng in r["value"]["ranges"]:
                reps.append(RepLabel(rng["start"], rng["end"], result, codes.split(",") if codes else []))
        out[next(iter(task["data"].values()))] = sorted(reps, key=lambda x: x.start)
    return out
