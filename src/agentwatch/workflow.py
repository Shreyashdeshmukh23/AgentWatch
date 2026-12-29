"""Planner -> (Coder -> Tester -> Reviewer) x rounds, then hidden-test labelling."""
from .agents.coder import write_code
from .agents.planner import plan
from .agents.reviewer import review
from .agents.tester import test_code
from .sandbox import run_tests
from .tracing import Tracer


def run_task(task, client, cfg, run_id, monitor=None):
    tracer = Tracer()
    context = {"task": task, "run_id": run_id, "round": 0}
    reply = plan(client, task, context)
    tracer.log("planner", "plan", reply.text, reply.tokens_in, reply.tokens_out)
    plan_text, feedback, code, stopped = reply.text, "", "", False

    for round_no in range(1, cfg["max_rounds"] + 1):
        context["round"] = round_no
        reply, code = write_code(client, task, plan_text, feedback, context)
        tracer.log("coder", "write_code", code, reply.tokens_in, reply.tokens_out)

        passed, error, message = test_code(task, code, cfg)
        tracer.log("tester", "run_tests", message or "passed", error_type=error, passed=passed)

        reply, accepted = review(client, task, code, passed, message, context)
        tracer.log("reviewer", "review", reply.text, reply.tokens_in, reply.tokens_out)
        if accepted:
            break
        feedback = f"{reply.text}\n{message}".strip()

        if monitor and round_no < cfg["max_rounds"] and monitor.should_stop(tracer.steps):
            stopped = True
            break

    success = None  # a stopped run has no honest label
    if not stopped:
        success = run_tests(code, task["hidden_tests"], task["imports"], cfg)[0]
    return {"run_id": run_id, "task_id": task["task_id"], "provider": cfg["provider"],
            "model": cfg["model"], "stopped_early": stopped, "success": success,
            "steps": tracer.steps}
