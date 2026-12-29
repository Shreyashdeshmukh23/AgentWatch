"""Metrics. The positive class is FAILURE."""
import numpy as np
from sklearn.metrics import f1_score, precision_score, recall_score


def score(runs, failed, predicted, k):
    total = after = good_stopped = 0
    for run, fail, flag in zip(runs, failed, predicted):
        tokens = [s["tokens_in"] + s["tokens_out"] for s in run["steps"]]
        total += sum(tokens)
        if flag:
            after += sum(tokens[k:])
            good_stopped += int(not fail)
    good = int(np.sum(np.asarray(failed) == 0))
    return {
        "precision": precision_score(failed, predicted, zero_division=0),
        "recall": recall_score(failed, predicted, zero_division=0),
        "f1": f1_score(failed, predicted, zero_division=0),
        "tokens_saved_pct": 100 * after / total if total else 0.0,
        "good_runs_stopped_pct": 100 * good_stopped / good if good else 0.0,
    }
