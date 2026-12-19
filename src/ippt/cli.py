"""Command line entry points used by the Makefile and dvc.yaml: `python -m ippt.cli <command>`."""

import argparse
import sys
from pathlib import Path

from ippt.common.log import get_logger
from ippt.scoring.features import FEATURE_NAMES

log = get_logger(__name__)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ippt")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("train-pose", "train-tcn", "train-judge"):
        sub.add_parser(name).add_argument("--config", required=True)
    pen = sub.add_parser("prepare-penn")
    pen.add_argument("--root", required=True)
    pen.add_argument("--out", required=True)
    exp = sub.add_parser("export")
    exp.add_argument("model", choices=["tcn", "judge"])
    exp.add_argument("--checkpoint", required=True)
    rc = sub.add_parser("prepare-repcount")
    rc.add_argument("--annotation", required=True)
    rc.add_argument("--videos", required=True)
    rc.add_argument("--station", required=True, choices=["push_up", "sit_up"])
    rc.add_argument("--pose", default="models/pose.onnx")
    rc.add_argument("--out", required=True)
    ver = sub.add_parser("write-versions")
    ver.add_argument("--models", default="models")
    vid = sub.add_parser("score-video")
    vid.add_argument("video")
    vid.add_argument("--station", required=True, choices=["push_up", "sit_up"])
    vid.add_argument("--pose", default="models/pose.onnx")
    vid.add_argument("--age", type=int)
    args = p.parse_args(argv)

    from ippt.common.config import load_yaml

    if args.cmd == "prepare-penn":
        from ippt.data.penn_action import convert_penn_action

        convert_penn_action(args.root, args.out)
    elif args.cmd == "prepare-repcount":
        from ippt.common.config import default_scoring
        from ippt.data.repcount import build_segmenter_data
        from ippt.inference.pose import OnnxPose

        n = build_segmenter_data(
            args.annotation, args.videos, args.station, OnnxPose(args.pose), default_scoring(), args.out
        )
        print(f"wrote {n} {args.station} clips to {args.out}")
    elif args.cmd == "write-versions":
        from ippt.inference.onnx_models import write_versions

        print(write_versions(args.models))
    elif args.cmd == "train-pose":
        from ippt.train.pose import PoseTrainConfig, train_pose

        print(train_pose(load_yaml(args.config, PoseTrainConfig)))
    elif args.cmd == "train-tcn":
        from ippt.train.tcn import TcnConfig, train_tcn

        print(train_tcn(load_yaml(args.config, TcnConfig)))
    elif args.cmd == "train-judge":
        from ippt.train.judge_model import JudgeConfig, train_judge

        print(train_judge(load_yaml(args.config, JudgeConfig)))
    elif args.cmd == "score-video":
        import json

        from ippt.common.config import default_rulebook, default_scoring
        from ippt.inference.pose import OnnxPose
        from ippt.inference.video import score_video
        from ippt.scoring.scorer import Scorer
        from ippt.scoring.segmenter import ThresholdPhaseModel

        st, cfg = args.station, default_scoring()
        result = score_video(
            args.video,
            st,
            OnnxPose(args.pose),
            lambda: Scorer(st, ThresholdPhaseModel(st, cfg), default_rulebook(), cfg),
            age=args.age,
        )
        print(json.dumps(result.to_dict(), indent=2))
    else:
        import json

        import torch

        from ippt.inference.onnx_models import JUDGE_LEN, REASON_CODES
        from ippt.scoring.segmenter import PHASES
        from ippt.train.export import export_onnx
        from ippt.train.judge_model import JudgeNet
        from ippt.train.tcn import TCN

        ckpt = Path(args.checkpoint)
        params = json.loads((ckpt.parent / "metrics.json").read_text())["params"]  # sizes it was trained with
        n = len(FEATURE_NAMES)
        model: torch.nn.Module
        if args.model == "tcn":
            model, sample = TCN(n, len(PHASES), params["channels"], params["layers"]), torch.zeros(1, 90, n)
        else:
            model, sample = JudgeNet(n, len(REASON_CODES), params["hidden"]), torch.zeros(1, JUDGE_LEN, n)
        model.load_state_dict(torch.load(ckpt))
        print(export_onnx(model, sample, ckpt.with_suffix(".onnx")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
