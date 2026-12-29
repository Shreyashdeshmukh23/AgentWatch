"""Live failure risk and early stop."""
from pathlib import Path

import joblib
import pandas as pd

from .features import NAMES, extract


class Monitor:
    def __init__(self, cfg):
        if not Path(cfg["model_file"]).exists():
            raise FileNotFoundError("No trained model. Run scripts/run_experiment.py first")
        saved = joblib.load(cfg["model_file"])  # only load model files you created
        if saved["provider"] != cfg["provider"] or saved.get("source_model") != cfg["model"]:
            raise FileNotFoundError("Model was trained on a different provider or model. Retrain it")
        self.model, self.k = saved["model"], saved["k"]
        self.threshold = cfg["risk_threshold"]

    def risk(self, steps):
        """Failure probability, or None before step k."""
        if len(steps) < self.k:
            return None
        X = pd.DataFrame([extract(steps, self.k)])[NAMES]
        return float(self.model.predict_proba(X)[0, 1])

    def should_stop(self, steps):
        if len(steps) != self.k:
            return False
        risk = self.risk(steps)
        return risk is not None and risk >= self.threshold
