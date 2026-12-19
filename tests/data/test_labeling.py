import cv2
import numpy as np

from ippt.common.keypoints import Detection
from ippt.labeling.label_studio import keypoints_from_export, rep_labels_from_export, tasks_with_predictions
from ippt.labeling.teacher import teacher_label


def _det():
    kp = np.zeros((17, 3))
    kp[:, 0], kp[:, 1], kp[:, 2] = 50, 100, 0.9
    return Detection(np.array([20.0, 40.0, 80.0, 160.0]), kp, 0.95)


def test_teacher_label_writes_yolo_lines_for_confident_people(tmp_path):
    frames = tmp_path / "frames"
    frames.mkdir()
    cv2.imwrite(str(frames / "a.jpg"), np.zeros((200, 100, 3), np.uint8))
    weak = _det()
    weak.score = 0.2
    out = tmp_path / "labels"
    n = teacher_label(frames, "unused", out, estimator=lambda img: [_det(), weak], min_conf=0.5)
    assert n == 1
    parts = (out / "a.txt").read_text().split()
    assert len(parts) == 5 + 17 * 3
    assert float(parts[1]) == 0.5 and float(parts[2]) == 0.5  # box centre (50,100) of a 100×200 image


def test_label_studio_keypoint_roundtrip():
    tasks = tasks_with_predictions({"s3://b/a.jpg": [_det()]}, width=100, height=200)
    assert tasks[0]["data"]["image"] == "s3://b/a.jpg"
    result = tasks[0]["predictions"][0]["result"]
    assert len(result) == 17 and result[0]["type"] == "keypointlabels"
    export = [{"data": tasks[0]["data"], "annotations": [{"result": result}]}]
    got = keypoints_from_export(export)
    np.testing.assert_allclose(got["s3://b/a.jpg"][:, :2], np.tile([50, 100], (17, 1)), atol=1e-2)


def test_rep_labels_from_export():
    export = [
        {
            "data": {"video": "a.mp4"},
            "annotations": [
                {
                    "result": [
                        {
                            "type": "timelinelabels",
                            "value": {"ranges": [{"start": 10, "end": 40}], "timelinelabels": ["valid"]},
                        },
                        {
                            "type": "timelinelabels",
                            "value": {
                                "ranges": [{"start": 50, "end": 80}],
                                "timelinelabels": ["no_count:P1,P3"],
                            },
                        },
                    ]
                }
            ],
        }
    ]
    reps = rep_labels_from_export(export)["a.mp4"]
    assert [(r.start, r.end, r.result, r.reasons) for r in reps] == [
        (10, 40, "valid", []),
        (50, 80, "no_count", ["P1", "P3"]),
    ]


def test_extract_frames_samples_at_requested_rate(tmp_path):
    from ippt.data.frames import extract_frames

    path = tmp_path / "v.avi"
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (32, 32))
    for _ in range(60):
        out.write(np.zeros((32, 32, 3), np.uint8))
    out.release()
    assert len(extract_frames(path, tmp_path / "f", fps=5)) == 10
