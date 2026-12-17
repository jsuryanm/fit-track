import yaml

from ippt.cli import main


def test_train_tcn_from_yaml_then_export(tmp_path):
    cfg = tmp_path / "tcn.yaml"
    cfg.write_text(
        yaml.safe_dump(
            {
                "out_dir": str(tmp_path / "m"),
                "data": None,
                "synth_attempts": 4,
                "epochs": 1,
                "steps_per_epoch": 2,
                "seq_len": 96,
            }
        )
    )
    assert main(["train-tcn", "--config", str(cfg)]) == 0
    assert (tmp_path / "m" / "tcn.pt").exists()
    assert main(["export", "tcn", "--checkpoint", str(tmp_path / "m" / "tcn.pt")]) == 0
    assert (tmp_path / "m" / "tcn.onnx").exists()
