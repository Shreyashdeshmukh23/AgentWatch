"""The tester is not an LLM: it runs the VISIBLE tests only."""
from ..sandbox import run_tests


def test_code(task, code, cfg):
    return run_tests(code, task["visible_tests"], task["imports"], cfg)
