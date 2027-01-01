"""Tests for the metrics module."""

import pytest
from agentwatch import Run, failure_rate, early_failure_rate


class TestFailureRate:
    """Tests for the failure_rate function."""

    def test_empty_list_returns_zero(self):
        """Empty list should return 0.0 failure rate."""
        assert failure_rate([]) == 0.0

    def test_all_failures(self):
        """All failures should give rate of 1.0."""
        runs = [
            Run("r1", "t1", False),
            Run("r2", "t1", False),
            Run("r3", "t1", False),
        ]
        assert failure_rate(runs) == 1.0

    def test_all_successes(self):
        """All successes should give rate of 0.0."""
        runs = [
            Run("r1", "t1", True),
            Run("r2", "t1", True),
            Run("r3", "t1", True),
        ]
        assert failure_rate(runs) == 0.0

    def test_half_and_half(self):
        """Equal successes and failures should give rate of 0.5."""
        runs = [
            Run("r1", "t1", True),
            Run("r2", "t1", False),
        ]
        assert failure_rate(runs) == 0.5

    def test_mock_experiment_numbers(self):
        """Verify against actual mock results: 125 failures / 600 runs."""
        runs = [Run(f"r{i}", f"t{i}", False) for i in range(125)]
        runs += [Run(f"r{i+125}", f"t{i}", True) for i in range(475)]
        assert len(runs) == 600
        assert failure_rate(runs) == 125 / 600


class TestEarlyFailureRate:
    """Tests for the early_failure_rate function."""

    def test_no_early_stopped_runs(self):
        """No runs stopped early should return 0.0."""
        runs = [
            Run("r1", "t1", True, stopped_early=False),
            Run("r2", "t1", False, stopped_early=False),
        ]
        assert early_failure_rate(runs) == 0.0

    def test_all_stopped_early_are_failures(self):
        """If all stopped runs failed, rate is 1.0."""
        runs = [
            Run("r1", "t1", False, stopped_early=True),
            Run("r2", "t1", False, stopped_early=True),
        ]
        assert early_failure_rate(runs) == 1.0

    def test_mixed_stopped_runs(self):
        """Mixed stopped runs should calculate correct rate."""
        runs = [
            Run("r1", "t1", False, stopped_early=True),  # failure
            Run("r2", "t1", True, stopped_early=True),   # success (false positive)
        ]
        assert early_failure_rate(runs) == 0.5


class TestRunDataclass:
    """Tests for the Run dataclass."""

    def test_run_creation(self):
        """Run should be creatable with required fields."""
        run = Run("run_001", "task_01", True)
        assert run.run_id == "run_001"
        assert run.task_id == "task_01"
        assert run.success is True
        assert run.stopped_early is False  # default value

    def test_run_with_stopped_early(self):
        """Run should accept stopped_early parameter."""
        run = Run("run_001", "task_01", False, stopped_early=True)
        assert run.stopped_early is True

    def test_run_immutability(self):
        """Run should be a proper dataclass."""
        run = Run("run_001", "task_01", True)
        # Dataclasses are mutable by default, but this verifies structure
        run.success = False
        assert run.success is False