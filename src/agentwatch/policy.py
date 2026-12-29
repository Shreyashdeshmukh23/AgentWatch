"""Replay one stop decision per eligible run using task-held-out scores."""
import pandas as pd


def token_count(steps):
    return sum(s["tokens_in"] + s["tokens_out"] for s in steps)


def decisions(runs, k, risks, folds):
    return pd.DataFrame([
        dict(run_id=r["run_id"], task_id=r["task_id"], fold=int(fold),
             repeat=int(len({s["output_hash"] for s in r["steps"][:k] if s["agent"] == "coder"}) < (k-1)//3),
             failed=int(not r["success"]), risk=float(p), checkpoint=k,
             remaining=token_count(r["steps"][k:]))
        for r, p, fold in zip(runs, risks, folds, strict=True)
    ])


def replay(frame, threshold, total_tokens):
    if not 0 <= threshold <= 1:
        raise ValueError("Threshold must be between zero and one")
    stop = frame.risk >= threshold
    bad = frame.failed == 1
    avoided = int(frame.loc[stop & bad, "remaining"].sum())
    lost = int(frame.loc[stop & ~bad, "remaining"].sum())
    return dict(caught=int((stop & bad).sum()), missed=int((~stop & bad).sum()),
                interrupted=int((stop & ~bad).sum()), preserved=int((~stop & ~bad).sum()),
                failed_tokens_avoided=avoided, successful_tokens_cut=lost,
                avoided_pct=100 * avoided / total_tokens if total_tokens else None)
