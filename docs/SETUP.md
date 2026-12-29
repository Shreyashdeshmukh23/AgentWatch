# Setup for real experiments

Do the Quick start in the README first.

## 1. Sandbox

Install Docker, start it, then:

```bash
docker pull python:3.12-slim
```

## 2. Model (choose one)

Edit `config.yaml`.

**Local, with Ollama**

```yaml
provider: ollama
model: <name of a coding model you have pulled>
sandbox: docker
```

**Hosted, any OpenAI-compatible API**

```yaml
provider: openai
model: <model name from your provider>
sandbox: docker
```

```bash
export LLM_BASE_URL="<provider's base URL, usually ending in /v1>"
export LLM_API_KEY="<your key>"
# Windows PowerShell: $env:LLM_API_KEY="<your key>"
```

Check the provider's price and rate limits first. Never commit your key.

## 3. Pilot, then collect

```bash
python scripts/download_mbpp.py
python scripts/collect_traces.py --tasks-file data/mbpp.jsonl --traces-file data/traces/real.jsonl --runs 50
```

Look at the pilot before going further:

- How many runs have more than 7 steps? Only those are used for prediction.
- Do those include both passes and failures?

If almost everything passes in the first round, try a smaller model or harder tasks.
You may need well over a thousand runs to get enough usable ones. Running the same command
with a larger `--runs` resumes and skips finished runs.

`checkpoint_k: 4` keeps more runs, but the repeat rule can never fire there because only
one code attempt exists. Choose `k` before looking at final results.

## 4. Evaluate and view

```bash
python scripts/run_experiment.py --traces-file data/traces/real.jsonl
```

This writes `docs/RESULTS.md`. To see real runs in the dashboard, set
`traces_file: data/traces/real.jsonl` in `config.yaml`.

## 5. Try early stopping

```bash
python scripts/collect_traces.py --tasks-file data/mbpp.jsonl --traces-file data/traces/early.jsonl --runs 50 --early-stop
```

Stopped runs have no pass/fail label, so keep them out of training data.
The saved model has seen the tasks used to train it, so treat this as a demo,
and quote the cross-validated numbers in `docs/RESULTS.md`.
