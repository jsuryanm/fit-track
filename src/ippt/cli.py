"""Command line entry points used by the Makefile and dvc.yaml: `python -m ippt.cli <command>`."""

import argparse
import sys
from pathlib import Path

from ippt.features import FEATURE_NAMES
from ippt.log import get_logger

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
    args = p.parse_args(argv)

    from ippt.config import load_yaml

    if args.cmd == "prepare-penn":
        from ippt.data.penn_action import convert_penn_action

        convert_penn_action(args.root, args.out)
    elif args.cmd == "train-pose":
        from ippt.train.pose import PoseTrainConfig, train_pose

        print(train_pose(load_yaml(args.config, PoseTrainConfig)))
    elif args.cmd == "train-tcn":
        from ippt.train.tcn import TcnConfig, train_tcn

        print(train_tcn(load_yaml(args.config, TcnConfig)))
    elif args.cmd == "train-judge":
        from ippt.train.judge_model import JudgeConfig, train_judge

        print(train_judge(load_yaml(args.config, JudgeConfig)))
    else:
        import json

        import torch

        from ippt.onnx_models import JUDGE_LEN, REASON_CODES
        from ippt.segmenter import PHASES
        from ippt.train.export import export_onnx
        from ippt.train.judge_model import JudgeNet
        from ippt.train.tcn import TCN

        ckpt = Path(args.checkpoint)
        params = json.loads((ckpt.parent / "metrics.json").read_text())["params"]  # sizes it was trained with
        n = len(FEATURE_NAMES)
        if args.model == "tcn":
            model, sample = TCN(n, len(PHASES), params["channels"], params["layers"]), torch.zeros(1, 90, n)
        else:
            model, sample = JudgeNet(n, len(REASON_CODES), params["hidden"]), torch.zeros(1, JUDGE_LEN, n)
        model.load_state_dict(torch.load(ckpt))
        print(export_onnx(model, sample, ckpt.with_suffix(".onnx")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
