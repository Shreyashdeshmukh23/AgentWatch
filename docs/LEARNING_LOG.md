# Bootcamp learning log

## Day 1 — Python engineering foundations (2026-12-29)

**Status: In progress**

### Covered

- Task, run, attempt, trace and outcome label.
- Failure rate and the importance of choosing the correct denominator.
- Data leakage at a prediction checkpoint.
- PowerShell and Python interpreter selection.
- Dependencies, virtual environment creation, activation and deactivation.
- Introduction to modules, packages and imports.

### Evidence from assessment

- Initial AgentWatch conceptual assessment: 5 of 8 questions correct.
- Virtual environment follow-up: 3 of 3 questions correct.
- Python 3.14.3 and Python 3.13, pip, Git and VS Code were verified in the learner's screenshot.

### Pending

- Review the zero-run edge case.
- Continue to classes, objects, and data structures and algorithms.

## Day 1.5 — Real-model validation (2027-01-01)

**Status: Summary**

### Environment ready

- **Docker**: ✅ Running, Python 3.12-slim verified
- **Ollama**: ✅ Running with models (codegemma:7b, deepseek-coder:1.3b, tinyllama)
- **GPU**: ✅ RTX 3050 (6GB VRAM) accelerating LLM inference
- **Config**: `provider: ollama`, `model: codegemma:7b`, `sandbox: docker`
- **All 22 tests passing**

### Real-model validation verified

**Pipeline working end-to-end:**
- Code generation from codegemma:7b ✅
- Docker sandbox execution ✅
- Test execution and feedback ✅
- Trace logging with step details ✅

**Data collected:**
- 50 pilot traces from MBPP benchmark
- Various step counts (4-10 steps per run)
- 50 unique runs, 0 duplicates

**Challenge:** Most runs succeed in 4 steps (round 1 acceptance), only 13 usable at checkpoint 7.

**For full experiment:** Need ~100 traces with balanced failures/successes at step 7.

### Next steps

1. Continue collecting traces tomorrow (need ~50 more for adequate evaluation)
2. Run experiment when 50+ usable runs collected with balanced outcomes
