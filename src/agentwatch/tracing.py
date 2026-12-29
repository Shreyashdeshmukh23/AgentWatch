"""One JSON line per run: its steps plus the final pass/fail label."""
import hashlib
import json
import time
from pathlib import Path


def fingerprint(text):
    normal = " ".join(text.split())
    return hashlib.sha256(normal.encode()).hexdigest()[:12]


class Tracer:
    def __init__(self):
        self.steps = []
        self._last = time.perf_counter()

    def log(self, agent, action, output="", tokens_in=0, tokens_out=0,
            error_type=None, passed=None):
        now = time.perf_counter()
        self.steps.append({
            "step": len(self.steps) + 1, "agent": agent, "action": action,
            "tokens_in": tokens_in, "tokens_out": tokens_out,
            "latency_ms": round((now - self._last) * 1000, 1),
            "error_type": error_type, "passed": passed,
            "output_hash": fingerprint(output), "output": output[:2000],
        })
        self._last = now


def save_run(path, run):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(json.dumps(run) + "\n")


def load_runs(path):
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
