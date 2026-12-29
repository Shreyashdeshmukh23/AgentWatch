# Results

> **MOCK DATA. These numbers only show that the code runs. Do not quote them.**

- Date: 2026-12-26
- Model: mock / mock-model
- Checkpoint: step 7
- Usable runs: 218 (125 failed) from 12 tasks

| method | precision | recall | f1 | tokens_saved_pct | good_runs_stopped_pct | avg_precision |
|---|---|---|---|---|---|---|
| repeat_rule | 0.84 | 0.82 | 0.83 | 26.42 | 20.43 | 0.79 |
| majority | 0.57 | 1.00 | 0.73 | 42.49 | 100.00 | 0.57 |
| logistic_regression | 0.84 | 0.82 | 0.83 | 26.42 | 20.43 | 0.79 |
| random_forest | 0.78 | 0.82 | 0.80 | 28.03 | 31.18 | 0.75 |

Logistic regression at threshold 0.5 across 600 runs. Flagged 102 failures and interrupted 19 eventual successes. Only failed runs contribute to the 48573 avoidable tokens out of 356351 total. Table percentages use eligible runs only and gross savings include false stops.
