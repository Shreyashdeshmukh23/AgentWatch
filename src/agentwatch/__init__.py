"""AgentWatch: early failure prediction for multi-agent LLM workflows."""

from agentwatch.metrics import Run, failure_rate, early_failure_rate, precision, recall, f1_score, compute_confusion_metrics

__all__ = ["Run", "failure_rate", "early_failure_rate", "precision", "recall", "f1_score", "compute_confusion_metrics"]

__version__ = "1.0.0"
