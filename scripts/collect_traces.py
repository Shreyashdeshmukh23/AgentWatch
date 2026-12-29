"""Run the agents many times and save labelled traces. Safe to stop and restart."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentwatch.config import load_config
from agentwatch.llm_client import LLMError, make_client
from agentwatch.monitor import Monitor
from agentwatch.sandbox import SandboxError, check_sandbox
from agentwatch.tasks import load_tasks
from agentwatch.tracing import load_runs, save_run
from agentwatch.workflow import run_task


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=50)
    for name in ("provider", "model", "sandbox", "tasks-file", "traces-file"):
        parser.add_argument(f"--{name}")
    parser.add_argument("--early-stop", action="store_true",
                        help="use the trained model to stop risky runs (not for training data)")
    args = vars(parser.parse_args())
    runs, early = args.pop("runs"), args.pop("early_stop")
    cfg = load_config(**args)
    if early and (not args["traces_file"] or Path(cfg["traces_file"]).resolve() == Path(load_config()["traces_file"]).resolve()):
        sys.exit("--early-stop needs its own --traces-file, to keep training data clean")

    try:
        check_sandbox(cfg)
        client = make_client(cfg)
        tasks = load_tasks(cfg["tasks_file"])
        monitor = Monitor(cfg) if early else None
        existing = load_runs(cfg["traces_file"])
        if any((r["provider"], r["model"], r.get("monitored", False)) !=
               (cfg["provider"], cfg["model"], early) for r in existing):
            sys.exit("Use a separate traces file for each model and monitoring mode")
        done = {r["run_id"] for r in existing}
        failures = 0
        for i in range(runs):
            task = tasks[i % len(tasks)]
            run_id = f"{cfg['provider']}-{cfg['model']}-{task['task_id']}-{i // len(tasks)}"
            if run_id in done:
                continue
            try:
                run = run_task(task, client, cfg, run_id, monitor)
            except LLMError as err:  # not the agents' fault, so never label it "failed"
                failures += 1
                print(f"skipped {run_id}: {err}")
                if failures >= 3:
                    sys.exit("Stopping after 3 model errors in a row. Run again to resume.")
                continue
            failures = 0
            run["monitored"] = early
            save_run(cfg["traces_file"], run)
            outcome = "stopped" if run["stopped_early"] else ("pass" if run["success"] else "FAIL")
            print(f"[{i + 1}/{runs}] {run_id}: {outcome} ({len(run['steps'])} steps)")
    except (SandboxError, LLMError, FileNotFoundError) as err:
        sys.exit(f"Error: {err}")


if __name__ == "__main__":
    main()
