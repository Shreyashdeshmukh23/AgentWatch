from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_config(path=None, **overrides):
    cfg = yaml.safe_load(Path(path or ROOT / "config.yaml").read_text())
    cfg.update({k: v for k, v in overrides.items() if v is not None})
    for key in ("tasks_file", "traces_file", "model_file"):
        cfg[key] = str(ROOT / cfg[key])  # absolute paths are kept as they are
    return cfg
