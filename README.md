# AgentWatch

**Status: ✅ Deployed | Real-model validated | Production API available**

AgentWatch is an early failure prediction system for multi-agent LLM coding workflows. It records agent execution traces, builds features available at a chosen checkpoint and compares predictive models against simple baselines.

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

## Results

Real-model validation completed with **codegemma:7b** on 207 real traces:

| Method | Precision | Recall | F1 | Token Savings |
|--------|-----------|--------|-----|---------------|
| Logistic Regression | 0.72 | 0.72 | **0.72** | **51%** ✅ |
| Random Forest | 0.71 | 0.56 | 0.62 | 38% |
| Majority Baseline | 0.65 | 1.00 | 0.79 | 69% |

**Logistic regression at threshold 0.7** achieves the best balance: 72% F1 score with 51% token savings. See [detailed results](docs/RESULTS.md).

## API Usage

The production API is available at `http://localhost:9999`:

```bash
# Health check
curl http://localhost:9999/health

# Get prediction
curl -X POST http://localhost:9999/predict -H "Content-Type: application/json" -d '{
  "tokens_total": 5000, "tokens_growth": 0.8, "coder_attempts": 1,
  "repeated_code": 0, "tests_failed": 0, "tests_passed": 1,
  "distinct_errors": 0, "timeouts": 0, "syntax_errors": 0,
  "last_code_length": 1500
}'

# Interactive docs
curl http://localhost:9999/docs
```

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
