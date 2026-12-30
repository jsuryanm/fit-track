import json

import cv2
import numpy as np
import pytest
from scipy.io import savemat

from ippt.common.config import default_scoring
from ippt.common.keypoints import KP
from ippt.data.penn_action import convert_penn_action, penn_label_to_yolo_lines, penn_to_coco
from ippt.data.repcount import build_segmenter_data, load_repcount, phase_labels
from ippt.data.splits import split_by_group
from ippt.data.synth import RepSpec, synth_attempt
from ippt.labeling.agreement import cohen_kappa
from ippt.scoring.features import frame_features


def test_penn_to_coco_maps_joints_and_zeroes_face_extras():
    j = np.zeros((13, 3))
    j[0] = (10, 20, 1)  # head
    j[1] = (30, 40, 1)  # left shoulder
    j[12] = (50, 60, 1)  # right ankle
    k = penn_to_coco(j)
    assert k.shape == (17, 3)
    assert tuple(k[KP.NOSE]) == (10, 20, 1)
    assert tuple(k[KP.L_SHOULDER]) == (30, 40, 1)
    assert tuple(k[KP.R_ANKLE]) == (50, 60, 1)
    assert (k[[KP.L_EYE, KP.R_EYE, KP.L_EAR, KP.R_EAR]] == 0).all()


def _label(T=2):
    x = np.tile(np.linspace(100, 220, 13), (T, 1))
    y = np.tile(np.linspace(50, 170, 13), (T, 1))
    return {"x": x, "y": y, "visibility": np.ones((T, 13)), "bbox": np.tile([90, 40, 230, 180], (T, 1))}


def test_penn_label_to_yolo_lines_normalises_and_flags_visibility():
    lines = penn_label_to_yolo_lines(_label(), width=320, height=240)
    assert len(lines) == 2
    parts = lines[0].split()
    assert parts[0] == "0" and len(parts) == 5 + 17 * 3
    cx, cy, w, h = map(float, parts[1:5])
    assert (cx, cy, w, h) == pytest.approx((160 / 320, 110 / 240, 140 / 320, 140 / 240), abs=1e-4)
    assert parts[5 + 2] == "2"  # nose: visible → YOLO flag 2
    assert parts[5 + 3 * KP.L_EYE + 2] == "0"  # eyes absent in Penn → flag 0


def test_convert_penn_action_writes_yolo_dataset(tmp_path):
    root = tmp_path / "Penn_Action"
    for seq, action in [("0001", "push_ups"), ("0002", "sit_ups"), ("0003", "squat")]:
        (root / "frames" / seq).mkdir(parents=True)
        (root / "labels").mkdir(exist_ok=True)
        for i in (1, 2):
            cv2.imwrite(str(root / "frames" / seq / f"{i:06d}.jpg"), np.zeros((240, 320, 3), np.uint8))
        savemat(root / "labels" / f"{seq}.mat", {**_label(), "action": action, "dimensions": [240, 320, 2]})
    out = tmp_path / "yolo"
    convert_penn_action(root, out)
    data_yaml = (out / "data.yaml").read_text()
    assert "kpt_shape: [17, 3]" in data_yaml and "flip_idx" in data_yaml
    labels = list(out.glob("labels/*/*.txt"))
    assert len(labels) == 4  # 2 sequences × 2 frames; the squat sequence is skipped
    assert len(list(out.glob("images/*/*.jpg"))) == 4


def test_load_repcount_reads_rep_spans_and_filters_classes(tmp_path):
    csv = tmp_path / "annotation.csv"
    csv.write_text(
        "name,class,count,L1,L2,L3,L4,L5,L6\n"
        "a.mp4,push_up,2,10,25,30,48,,\n"
        "b.mp4,squat,1,1,9,,,,\n"
        "c.mp4,situp,3,5,20,22,40,42,60\n"
    )
    clips = load_repcount(csv)
    assert [c.video for c in clips] == ["a.mp4", "c.mp4"]
    assert clips[0].reps == [(10, 25), (30, 48)]
    assert clips[1].reps == [(5, 20), (22, 40), (42, 60)]


def test_phase_labels_follow_the_rep_shape():
    frames = synth_attempt("push_up", [RepSpec(None)] * 2, fps=30)
    feats = np.array([frame_features(f.detections[0].keypoints) for f in frames])
    reps = [(15, 63), (72, 120)]  # frame spans of the two 48-frame Reps
    labels = phase_labels(feats, reps, "push_up", default_scoring())
    assert len(labels) == len(frames)
    assert labels[0] == "top" and labels[66] == "top"
    assert {"going_down", "bottom", "going_up"} <= set(labels[15:64])
    first = labels[15:64]
    assert first.index("going_down") < first.index("bottom") < first.index("going_up")


def test_split_by_group_never_splits_a_group():
    items = [{"clip": f"c{i % 10}", "n": i} for i in range(100)]
    s = split_by_group(items, key=lambda x: x["clip"], seed=1)
    groups = {name: {x["clip"] for x in part} for name, part in s.items()}
    assert groups["train"].isdisjoint(groups["val"]) and groups["train"].isdisjoint(groups["test"])
    assert groups["val"].isdisjoint(groups["test"])
    assert sum(len(p) for p in s.values()) == 100
    assert s == split_by_group(items, key=lambda x: x["clip"], seed=1)  # deterministic


def test_cohen_kappa_known_values():
    assert cohen_kappa([1, 1, 1, 0, 0], [1, 1, 0, 0, 0]) == pytest.approx(0.6154, abs=1e-4)
    assert cohen_kappa(["a", "b", "a"], ["a", "b", "a"]) == 1.0
    assert cohen_kappa([1, 0, 1, 0], [0, 1, 0, 1]) == -1.0
    json.dumps(cohen_kappa([1, 1], [1, 1]))  # all-same labels: defined as 1.0, not NaN


def test_build_segmenter_data_writes_the_layout_load_sequences_reads(tmp_path):
    from ippt.data.synth import RepSpec, synth_attempt
    from ippt.scoring.segmenter import PHASES
    load_sequences = pytest.importorskip("ippt.train.tcn").load_sequences  # needs torch, not in CI

    frames = synth_attempt("push_up", [RepSpec(None, 1.6)] * 3, fps=30)
    videos = tmp_path / "videos"
    videos.mkdir()
    writer = cv2.VideoWriter(str(videos / "a.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (64, 64))
    for _ in frames:
        writer.write(np.zeros((64, 64, 3), np.uint8))
    writer.release()
    csv = tmp_path / "annotation.csv"
    csv.write_text("name,class,count,L1,L2,L3,L4\na.mp4,push_up,2,20,70,80,130\n")

    calls = iter(frames)  # the fake pose "sees" the synthetic Attempt, one Frame per decoded video frame
    n = build_segmenter_data(
        csv,
        videos,
        "push_up",
        lambda _img: next(calls).detections,
        default_scoring(),
        tmp_path / "out.npz",
        sample_fps=30,
    )

    feats, labels = load_sequences(tmp_path / "out.npz")
    assert n == 1 and len(feats) == 1 and len(feats[0]) == len(labels[0])
    assert set(labels[0]) <= set(range(len(PHASES)))
    assert PHASES.index("bottom") in labels[0]


def test_write_versions_hashes_the_model_files(tmp_path):
    from ippt.common.exceptions import ModelError
    from ippt.inference.onnx_models import write_versions

    with pytest.raises(ModelError):
        write_versions(tmp_path)
    (tmp_path / "pose.onnx").write_bytes(b"a")
    (tmp_path / "tcn_push_up.onnx").write_bytes(b"b")
    (tmp_path / "other.onnx").write_bytes(b"c")
    versions = write_versions(tmp_path)
    assert set(versions) == {"pose", "tcn_push_up"}
    assert json.loads((tmp_path / "versions.json").read_text()) == versions
