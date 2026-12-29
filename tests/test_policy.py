import pandas as pd
import pytest
from agentwatch.policy import replay
from agentwatch.train import experiment
from agentwatch.sandbox import run_tests, SandboxError

def test_false_stops_never_count_as_savings():
    f = pd.DataFrame(dict(failed=[1,0,1],risk=[.5,.9,.3],remaining=[20,100,10]))
    p = replay(f,.5,200)
    assert (p["caught"], p["interrupted"], p["missed"]) == (1,1,1)
    assert p["avoided_pct"] == 10
    assert replay(f,.5,0)["avoided_pct"] is None

def test_checkpoint_and_censoring():
    with pytest.raises(ValueError,match="reviewer"):
        experiment([],5)
    with pytest.raises(ValueError,match="complete"):
        experiment([dict(monitored=True)],7)

def test_direct_sandbox_guard():
    with pytest.raises(SandboxError):
        run_tests("",[],[],dict(provider="ollama",sandbox="subprocess"))
