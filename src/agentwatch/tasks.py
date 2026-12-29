"""Load tasks. Agents see only `prompt` and `visible_tests`."""
import json
from pathlib import Path

REQUIRED = {"task_id", "prompt", "entry_point", "visible_tests", "hidden_tests", "reference"}


def load_tasks(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. See docs/SETUP.md")
    tasks = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for task in tasks:
        missing = REQUIRED - task.keys()
        if missing:
            raise ValueError(f"Task {task.get('task_id')} is missing {missing}")
        task.setdefault("imports", [])
    return tasks
