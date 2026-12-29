# AgentWatch: Early Failure Prediction for Multi-Agent LLM Workflows

Status: implemented and tested in mock mode. No real-model results yet.

## 1. Goal

AI agents can loop, go wrong and waste tokens before anyone notices. AgentWatch watches the first few steps of a run and estimates the chance that the run will fail, so it can be stopped early.

The agents solve small Python coding tasks. Hidden unit tests decide automatically whether each run passed or failed, so no manual labelling is needed.

## 2. How it works

```
Task
  |
  v
Planner -> Coder -> Tester -> Reviewer
              ^                  |
              +---- retry -------+      (limited number of rounds)
  |
  v
Trace logger  -> one record per step
  |
  v
Hidden tests  -> label: pass or fail
  |
  v
Feature builder (first k steps only) -> Model -> failure risk -> Dashboard
```

| Part | What it does |
|---|---|
| Planner | Turns the task into a short plan |
| Coder | Writes the Python function |
| Tester | Runs the code on the **visible** example tests |
| Reviewer | Reads the errors and either accepts or asks for a retry |
| Trace logger | Saves agent, action, tokens, time and errors for each step |
| Evaluator | Runs the **hidden** tests after the run ends |
| Predictor | Estimates failure risk from the early steps |
| Dashboard | Replays a run and shows its risk |

## 3. Folder structure

```
agentwatch/
├── README.md
├── LICENSE
├── requirements.txt
├── pyproject.toml
├── .env.example            # key names only, never real keys
├── .gitignore
├── config.yaml             # model, max rounds, checkpoint k
├── docs/
│   ├── ARCHITECTURE.md
│   ├── SETUP.md
│   └── RESULTS.md          # filled in from real experiments
├── src/agentwatch/
│   ├── config.py
│   ├── llm_client.py       # one interface: mock, local or API model
│   ├── agents/             # planner.py, coder.py, tester.py, reviewer.py
│   ├── workflow.py         # runs the agents in order
│   ├── sandbox.py          # runs generated code in isolation
│   ├── tracing.py          # writes traces
│   ├── tasks.py            # loads tasks, splits visible and hidden tests
│   ├── features.py         # trace -> numbers
│   ├── train.py            # trains the models
│   ├── evaluate.py         # metrics and baselines
│   └── monitor.py          # live risk and early stop
├── scripts/                # collect, experiment, task preparation
├── dashboard/app.py        # Streamlit
├── data/                   # sample tasks; traces are created locally
└── tests/
```

## 4. Data

**Tasks:** 12 hand-written samples for demos, and sanitized MBPP for experiments. Each has one visible test and at least one hidden test.

**One JSON line per run**, holding the label and a list of steps:

| Field | Example |
|---|---|
| step | 3 |
| agent, action | tester, run_tests |
| tokens_in, tokens_out | 420, 180 |
| latency_ms | 1350 |
| error_type | AssertionError |
| output_hash, output | used to spot repeated output; output is shortened |

Each run also stores run_id, task_id, provider, model and success.

**Features:** token total and growth, code attempts, repeated code, visible tests passed and failed, error types, code length. Time per step is logged but not used, because it depends on the machine.

The default checkpoint is k = 7, the end of the second round.

## 5. Prediction and evaluation

Models, from simplest to strongest:

1. Always guess the most common outcome
2. Rule: stop after identical code appears twice
3. Logistic regression
4. Random forest

Measures: precision, recall, F1, tokens saved by early stopping, and the share of good runs wrongly stopped.

## 6. Rules that keep the results honest

- Hidden tests are never shown to any agent.
- Features use only the first k steps.
- Runs that already ended by step k are left out of that evaluation.
- All runs of one task go in either training or testing, never both.
- Mock data is only for checking the code. It never appears in the results.

## 7. Safety

Generated code is untrusted. It runs inside a Docker container with no network, a time limit and a memory limit. Mock mode may use a plain subprocess, which is not a security boundary.

## 8. Tools

Python, scikit-learn, pandas, Streamlit, pytest, Docker. The LLM can be a local model or a hosted API.

## 9. Limits

This studies one workflow on small coding tasks. The results may not carry over to other agents or business processes.
