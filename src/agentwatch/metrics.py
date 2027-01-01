"""Metrics calculations for AgentWatch run evaluation."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Run:
    """A single execution run with its outcome.

    Attributes:
        run_id: Unique identifier for the run
        task_id: Identifier of the task being executed
        success: Whether the run eventually succeeded
        stopped_early: Whether the run was interrupted before completion
    """
    run_id: str
    task_id: str
    success: bool
    stopped_early: bool = False


def failure_rate(runs: list[Run]) -> float:
    """Calculate the failure rate as failures / total runs.

    Args:
        runs: List of Run objects to evaluate

    Returns:
        Failure rate as a float between 0 and 1.
        Returns 0.0 for empty list.
    """
    if not runs:
        return 0.0
    failures = sum(1 for r in runs if not r.success)
    return failures / len(runs)


def early_failure_rate(runs: list[Run]) -> float:
    """Calculate failure rate for runs stopped before prediction checkpoint.

    This measures what fraction of early-stopped runs were truly failures,
    which is important for evaluating the cost of false positives.

    Args:
        runs: List of Run objects to evaluate

    Returns:
        Early failure rate as float. Returns 0.0 if no runs were stopped early.
    """
    stopped_runs = [r for r in runs if r.stopped_early]
    if not stopped_runs:
        return 0.0
    failures = sum(1 for r in stopped_runs if not r.success)
    return failures / len(stopped_runs)


def compute_confusion_metrics(runs: list[Run], threshold: float = 0.5) -> dict[str, int]:
    """Compute confusion matrix elements from runs stopped by early detection.

    Args:
        runs: All runs (stopped early and continued to completion)
        threshold: The prediction threshold (kept for API compatibility)

    Returns:
        Dictionary with: true_positives, false_positives,
                         true_negatives, false_negatives
    """
    true_positives = sum(1 for r in runs
                          if r.stopped_early and not r.success)
    false_positives = sum(1 for r in runs
                           if r.stopped_early and r.success)
    true_negatives = sum(1 for r in runs
                          if not r.stopped_early and r.success)
    false_negatives = sum(1 for r in runs
                           if not r.stopped_early and not r.success)
    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "true_negatives": true_negatives,
        "false_negatives": false_negatives,
    }


def precision(runs: list[Run]) -> Optional[float]:
    """Calculate precision: TP / (TP + FP).

    Measures how many flagged runs were actually failures.
    """
    metrics = compute_confusion_metrics(runs)
    tp = metrics["true_positives"]
    fp = metrics["false_positives"]
    if tp + fp == 0:
        return None
    return tp / (tp + fp)


def recall(runs: list[Run]) -> Optional[float]:
    """Calculate recall: TP / (TP + FN).

    Measures how many actual failures were detected.
    """
    metrics = compute_confusion_metrics(runs)
    tp = metrics["true_positives"]
    fn = metrics["false_negatives"]
    if tp + fn == 0:
        return None
    return tp / (tp + fn)


def f1_score(runs: list[Run]) -> Optional[float]:
    """Calculate F1 score: harmonic mean of precision and recall."""
    p = precision(runs)
    r = recall(runs)
    if p is None or r is None or (p + r) == 0:
        return None
    return 2 * (p * r) / (p + r)