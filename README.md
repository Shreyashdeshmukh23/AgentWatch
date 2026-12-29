# AgentWatch

**Status: In development | Mock prototype | Real-model validation pending**

AgentWatch is a learning and research project exploring early failure prediction in multi-agent LLM coding workflows. It records agent execution traces, builds features available at a chosen checkpoint and compares predictive models against simple baselines.

## Problem

Coding agents may waste time and tokens repeating unsuccessful attempts. Can early execution signals identify runs that will eventually fail, without unnecessarily interrupting successful runs?

## Architecture

```mermaid
flowchart TD
    A[Task] --> B[Planner]
    B --> C[Coder]
    C --> D[Tester]
    D --> E[Reviewer]
    E -->|Retry| C
    E -->|Finish| F[Hidden test evaluation]
    B --> G[Trace logger]
    C --> G
    D --> G
    E --> G
    G --> H[Checkpoint features]
    H --> I[Failure-risk model]
    I --> J[Dashboard]
    F --> K[Outcome labels for training]
    K --> I
```

Features are extracted from early steps only. Final outcomes are labels for training and evaluation. Cross-validation groups runs by task to prevent a task appearing in both training and validation.

## Prototype capabilities

- Four-agent coding workflow with retries, tracing and test-based outcome labels.
- Mock, local and OpenAI-compatible model adapters.
- Early-checkpoint features, majority and repeated-code baselines, logistic regression and random forest.
- Task-grouped evaluation with precision, recall, F1 and simulated early-stop tradeoffs.
- Interactive Streamlit dashboard with threshold selection and run replay.
- Automated tests for workflow, features and policy.

## Run the local mock demo

Use Python 3.12 (the original validated lab version). Python 3.13 is being used for bootcamp exercises; full dependency compatibility on that version has yet to be verified.

From the repository root in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts/collect_traces.py --provider mock --sandbox subprocess --runs 600
.\.venv\Scripts\python.exe scripts/run_experiment.py
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

For Linux/macOS, create the virtual environment with `python3.12 -m venv .venv` and use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

The repository intentionally excludes generated traces and trained model files; the demo commands recreate them. The mock provider produces synthetic behavior and is useful for testing plumbing only. The subprocess mode is allowed only for the built-in mock provider. Real generated code requires the Docker sandbox; see [real-experiment setup](docs/SETUP.md).

## Evidence and limitations

The earlier local mock demo used 600 runs over 12 sample tasks. Its recorded 218 eligible runs at checkpoint 7 and the prior simulated results are documented in [mock results](data/traces/mock_results.md). They do not establish effectiveness, actual cost savings, or a machine learning advantage on real AI agents.

No real-model experiment has been completed. Real-model validation, reproducibility checks, security review, and evaluation on held-out tasks are pending. See [real results](docs/RESULTS.md).

## Repository layout

| Path | Purpose |
|---|---|
| `src/agentwatch/` | Workflow, trace logging, model clients, feature engineering, evaluation and monitoring |
| `scripts/` | Task setup, trace collection and training experiments |
| `dashboard/` | Streamlit dashboard |
| `data/` | Sample tasks and mock summary; generated traces remain local |
| `tests/` | Automated tests |
| `docs/` | Architecture, setup, roadmap and learning record |

## Development roadmap

- [90-day roadmap](docs/ROADMAP.md)
- [Bootcamp learning log](docs/LEARNING_LOG.md)
- [Architecture details](docs/ARCHITECTURE.md)
- [Getting started](START_HERE.md)

## Credits and license

The optional sanitized [MBPP benchmark](https://github.com/google-research/google-research/tree/master/mbpp) is available from Google Research under CC BY 4.0; its dataset is downloaded separately by a script. This repository uses the existing MIT license.

Never commit API keys, private prompts or sensitive execution traces.
