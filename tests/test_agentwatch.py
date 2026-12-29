import json

import pytest

from agentwatch.config import load_config
from agentwatch.features import eligible, extract
from agentwatch.llm_client import MockClient
from agentwatch.sandbox import SandboxError, check_sandbox, run_tests
from agentwatch.tasks import load_tasks
from agentwatch.workflow import run_task


@pytest.fixture
def cfg():
    return load_config(provider="mock", sandbox="subprocess")


@pytest.fixture
def tasks(cfg):
    return load_tasks(cfg["tasks_file"])


def test_sample_references_pass_all_tests(cfg, tasks):
    for t in tasks:
        passed, _, message = run_tests(t["reference"], t["visible_tests"] + t["hidden_tests"],
                                       t["imports"], cfg)
        assert passed, f"{t['task_id']}: {message}"


def test_wrong_code_fails(cfg):
    result = run_tests("def f():\n    return 1", ["assert f() == 2"], [], cfg)
    assert result[:2] == (False, "AssertionError")


def test_early_exit_does_not_count_as_pass(cfg):
    assert not run_tests("import sys\nsys.exit(0)", ["assert False"], [], cfg)[0]


def test_timeout(cfg):
    cfg["sandbox_timeout"] = 1
    assert run_tests("while True:\n    pass", [], [], cfg)[1] == "Timeout"


def test_subprocess_sandbox_refused_for_real_models(cfg):
    with pytest.raises(SandboxError):
        check_sandbox({**cfg, "provider": "ollama"})


def test_workflow_never_shows_hidden_tests(cfg, tasks):
    seen = []

    class Spy(MockClient):
        def complete(self, role, system, user, context=None):
            seen.append(user)
            return super().complete(role, system, user, context)

    run = run_task(tasks[0], Spy(), cfg, "r1")
    assert run["success"] in (True, False)
    text = "\n".join(seen) + json.dumps(run["steps"])
    assert not any(test in text for test in tasks[0]["hidden_tests"])


def test_features_ignore_later_steps(cfg, tasks):
    steps = run_task(tasks[0], MockClient(), cfg, "r2")["steps"]
    assert extract(steps, 4) == extract(steps[:4], 4)


def test_finished_and_stopped_runs_are_excluded():
    runs = [{"success": True, "steps": [0] * 4}, {"success": None, "steps": [0] * 10},
            {"success": False, "steps": [0] * 10}]
    assert eligible(runs, 7) == [runs[2]]
