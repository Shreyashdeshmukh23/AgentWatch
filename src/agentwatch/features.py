"""Turn the first k steps of a run into numbers. Nothing after step k is used."""

NAMES = ["tokens_total", "tokens_growth", "coder_attempts", "repeated_code",
         "tests_failed", "tests_passed", "distinct_errors", "timeouts",
         "syntax_errors", "last_code_length"]
# Latency is logged but left out: it depends on the machine and server load.


def extract(steps, k):
    head = steps[:k]
    tokens = [s["tokens_in"] + s["tokens_out"] for s in head if s["agent"] != "tester"]
    code = [s for s in head if s["agent"] == "coder"]
    errors = [s["error_type"] for s in head if s["error_type"]]
    values = [
        sum(tokens),
        tokens[-1] - tokens[0] if tokens else 0,
        len(code),
        len(code) - len({s["output_hash"] for s in code}),
        sum(s["passed"] is False for s in head),
        sum(s["passed"] is True for s in head),
        len(set(errors)),
        errors.count("Timeout"),
        errors.count("SyntaxError"),
        len(code[-1]["output"]) if code else 0,
    ]
    return dict(zip(NAMES, values))


def eligible(runs, k):
    """Labelled runs still going after step k. Finished runs need no prediction."""
    return [r for r in runs if r["success"] is not None and len(r["steps"]) > k]
