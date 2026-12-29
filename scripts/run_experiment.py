"""Evaluate models on collected traces, save one model and write the results."""
import argparse
import hashlib
import json

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentwatch.config import ROOT, load_config
from agentwatch.tracing import load_runs
from agentwatch.policy import token_count, replay
from agentwatch.train import experiment, save_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--traces-file")
    parser.add_argument("--k", type=int)
    args = parser.parse_args()
    cfg = load_config(traces_file=args.traces_file)
    k = cfg["checkpoint_k"] if args.k is None else args.k

    runs = load_runs(cfg["traces_file"])
    sources = {(r["provider"], r["model"]) for r in runs}
    if len(sources) != 1:
        sys.exit(f"Need traces from exactly one model, found: {sorted(sources) or 'no traces'}")
    provider, model = sources.pop()
    audit = {}
    try:
        table, info, X, failed = experiment(runs, k, cfg["risk_threshold"], audit=audit)
    except ValueError as err:
        sys.exit(str(err))
    save_model(X, failed, k, cfg["model_file"], provider, model)
    path = Path(cfg["traces_file"])
    total = sum(token_count(r["steps"]) for r in runs)
    frame = audit["decisions"]
    path.with_suffix(".audit.json").write_text(json.dumps({
        "digest": hashlib.sha256(path.read_bytes()).hexdigest(),
        "decisions": frame.to_dict("records"), "total_tokens": total}))
    policy = replay(frame, cfg["risk_threshold"], total)

    lines = ["| method | " + " | ".join(table.columns) + " |",
             "|---" * (len(table.columns) + 1) + "|"]
    for name, row in table.iterrows():
        lines.append(f"| {name} | " + " | ".join(f"{v:.2f}" for v in row) + " |")
    mock = provider == "mock"
    warning = ("> **MOCK DATA. These numbers only show that the code runs. "
               "Do not quote them.**\n\n") if mock else ""
    report = (f"# Results\n\n{warning}Date: {date.today()}  \nModel: {provider} / {model}  \n"
              f"Checkpoint: step {k}  \nUsable runs: {info['usable_runs']} "
              f"({info['failed']} failed) from {info['tasks']} tasks\n\n" + "\n".join(lines) + "\n")
    report += (f"\nLogistic regression at threshold {cfg['risk_threshold']} across {len(runs)} runs. "
               f"Flagged {policy['caught']} failures and interrupted {policy['interrupted']} eventual successes. "
               f"Only failed runs contribute to the {policy['failed_tokens_avoided']} avoidable tokens "
               f"out of {total} total. Table percentages use eligible runs only and gross savings include false stops.\n")
    # Mock reports go next to the traces so they never overwrite real results.
    out = Path(cfg["traces_file"]).with_name("mock_results.md") if mock else ROOT / "docs/RESULTS.md"
    out.write_text(report)
    print(report)
    print(f"Saved {out} and {cfg['model_file']}")


if __name__ == "__main__":
    main()
