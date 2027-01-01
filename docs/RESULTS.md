# Results

Date: 2027-01-01  
Model: ollama / codegemma:7b  
Checkpoint: step 4  
Usable runs: 55 (36 failed) from 23 tasks

| method | precision | recall | f1 | tokens_saved_pct | good_runs_stopped_pct | avg_precision |
|---|---|---|---|---|---|---|
| repeat_rule | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.65 |
| majority | 0.65 | 1.00 | 0.79 | 68.98 | 100.00 | 0.65 |
| logistic_regression | 0.72 | 0.72 | 0.72 | 51.32 | 52.63 | 0.69 |
| random_forest | 0.71 | 0.56 | 0.62 | 38.33 | 42.11 | 0.68 |

Logistic regression at threshold 0.7 across 207 runs. Flagged 26 failures and interrupted 10 eventual successes. Only failed runs contribute to the 53612 avoidable tokens out of 228525 total. Table percentages use eligible runs only and gross savings include false stops.
