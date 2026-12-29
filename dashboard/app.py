"""Run using python -m streamlit run dashboard/app.py"""
import hashlib
import json
import sys
from pathlib import Path
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agentwatch.config import load_config
from agentwatch.policy import replay, token_count
from agentwatch.tracing import load_runs

st.set_page_config(page_title="AgentWatch", layout="wide")
cfg = load_config()
path = Path(cfg["traces_file"])
runs = load_runs(path)
st.title("AgentWatch")
if not runs:
    st.info("Follow the collection instructions in README.md first.")
    st.stop()
if any(r["provider"] == "mock" for r in runs):
    st.warning("Mock agents • For testing only. These results do not measure real AI performance.")
audit_file = path.with_suffix(".audit.json")
audit = json.loads(audit_file.read_text()) if audit_file.exists() else {}
scores = {}
if audit.get("digest") == hashlib.sha256(path.read_bytes()).hexdigest():
    frame = pd.DataFrame(audit["decisions"])
    scores = dict(zip(frame.run_id, frame.risk))
    k = int(frame.checkpoint.iloc[0])
    st.subheader("Would you stop this run?")
    st.caption(f"{len(runs)} runs  ·  {len(frame)} still active after step {k}  ·  "
               "Each score comes from a model trained on other tasks.")
    threshold = st.slider("Flag when the failure score reaches", 0., 1., float(cfg["risk_threshold"]), .01)
    p = replay(frame, threshold, audit["total_tokens"])
    base = replay(frame.assign(risk=frame.repeat), .5, audit["total_tokens"])
    a,b,c = st.columns(3)
    a.metric("Failures flagged", f"{p['caught']} / {frame.failed.sum()}")
    b.metric("Successes interrupted", f"{p['interrupted']} / {len(frame)-frame.failed.sum()}")
    c.metric("Avoidable tokens on failed runs", "Unknown" if p["avoided_pct"] is None else f"{p['avoided_pct']:.1f}%")
    st.caption("Token percentage uses all recorded tokens. Stopping a successful run earns no savings here.")
    st.dataframe(pd.DataFrame([p,base], index=["Logistic regression","Repeated code"]).drop(columns="avoided_pct").rename(columns=lambda x:x.replace("_"," ").title()))
    select = st.selectbox("Review cases", ["False alarms","Missed failures","Flagged failures","All eligible","All runs"], index=3)
    flagged = frame.risk >= threshold
    bad = frame.failed == 1
    filters = {"False alarms":flagged & ~bad,"Missed failures":~flagged & bad,
               "Flagged failures":flagged & bad,"All eligible":frame.risk.notna()}
    if select in filters:
        ids = set(frame.loc[filters[select],"run_id"])
        runs = [r for r in runs if r["run_id"] in ids]
else:
    st.info("Run scripts/run_experiment.py on this trace file for fresh held-out scores.")
if not runs:
    st.info("No cases match this filter.")
    st.stop()
st.subheader("Execution replay")
by_id = {r["run_id"]:r for r in runs}
run = by_id[st.selectbox("Run", list(by_id))]
n = len(run["steps"])
shown = st.slider("Replay up to step",1,n,n)
steps = run["steps"][:shown]
st.caption(f"{token_count(steps)} tokens so far")
if run["run_id"] in scores and shown >= k:
    risk = scores[run["run_id"]]
    st.write(f"Step {k} score {risk:.1%} · {'Flag' if risk >= threshold else 'Continue'}")
st.dataframe(pd.DataFrame(steps)[["step","agent","action","tokens_in","tokens_out","error_type","passed"]],hide_index=True)
step = st.selectbox("Show output of step", [s["step"] for s in steps])
st.code(steps[step-1]["output"] or "(empty)")
if shown == n:
    st.write("Hidden tests", {True:"Passed", False:"Failed", None:"Unlabelled"}[run["success"]])
