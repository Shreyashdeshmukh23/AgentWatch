"""Compare baselines and models using folds that never share a task."""
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .evaluate import score
from .policy import decisions
from sklearn.metrics import average_precision_score
from .features import NAMES, eligible, extract


def models():
    return {
        "majority": DummyClassifier(strategy="most_frequent"),
        "logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "random_forest": RandomForestClassifier(n_estimators=200, min_samples_leaf=3,
                                                random_state=0),
    }


def experiment(runs, k, threshold=0.5, folds=5, audit=None):
    if k < 4 or (k - 1) % 3:
        raise ValueError("Use a reviewer checkpoint such as 4, 7 or 10")
    if any(r.get("monitored") or r.get("stopped_early") or r["success"] is None for r in runs):
        raise ValueError("Use complete runs collected without early stopping")
    runs = eligible(runs, k)
    failed = np.array([0 if r["success"] else 1 for r in runs])
    groups = np.array([r["task_id"] for r in runs])
    counts = np.bincount(failed, minlength=2)
    if len(set(groups)) < folds or counts.min() < folds:
        raise ValueError(
            f"Not enough data: {len(runs)} usable runs, {counts[1]} failed, {counts[0]} passed, "
            f"{len(set(groups))} tasks. Need at least {folds} of each. Collect more traces.")
    X = pd.DataFrame([extract(r["steps"], k) for r in runs])[NAMES]
    splits = list(StratifiedGroupKFold(folds, shuffle=True, random_state=0)
                  .split(X, failed, groups))
    rows = {"repeat_rule": score(runs, failed, (X["repeated_code"] > 0).astype(int), k)}
    for name, model in models().items():
        predicted = np.zeros(len(runs), dtype=int)
        risks = np.zeros(len(runs))
        fold_ids = np.zeros(len(runs), dtype=int)
        for fold, (train_index, test_index) in enumerate(splits):
            y_train = failed[train_index]
            if len(set(y_train)) < 2:
                raise ValueError("A training fold has only one outcome. Collect more traces.")
            model.fit(X.iloc[train_index], y_train)
            risk = model.predict_proba(X.iloc[test_index])[:, 1]
            risks[test_index] = risk
            fold_ids[test_index] = fold
            predicted[test_index] = (risk >= threshold).astype(int)
        rows[name] = score(runs, failed, predicted, k)
        rows[name]["avg_precision"] = average_precision_score(failed, risks)
        if audit is not None and name == "logistic_regression":
            audit["decisions"] = decisions(runs, k, risks, fold_ids)
    rows["repeat_rule"]["avg_precision"] = average_precision_score(failed, (X["repeated_code"] > 0).astype(int))
    info = {"usable_runs": len(runs), "failed": int(counts[1]), "tasks": len(set(groups))}
    return pd.DataFrame(rows).T, info, X, failed


def save_model(X, failed, k, path, provider, source_model, name="logistic_regression"):
    """Fit on all usable runs, for the live monitor and dashboard."""
    model = models()[name].fit(X, failed)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "k": k, "provider": provider, "source_model": source_model}, path)
