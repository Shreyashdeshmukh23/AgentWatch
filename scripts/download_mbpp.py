"""Download sanitized MBPP (Google Research, CC BY 4.0) and convert it."""
import json
import re
import urllib.request
from pathlib import Path

URL = ("https://raw.githubusercontent.com/google-research/google-research/"
       "master/mbpp/sanitized-mbpp.json")

with urllib.request.urlopen(URL, timeout=60) as response:
    data = json.load(response)

rows = []
for item in data:
    tests = item["test_list"]
    names = re.findall(r"^def\s+(\w+)", item["code"], re.M)
    entry = next((n for n in names if re.search(rf"\b{n}\s*\(", tests[0])), None)
    if entry is None or len(tests) < 2:
        continue
    rows.append({"task_id": f"mbpp-{item['task_id']}", "entry_point": entry,
                 "prompt": item["prompt"], "imports": item["test_imports"],
                 "visible_tests": tests[:1], "hidden_tests": tests[1:],
                 "reference": item["code"]})

out = Path(__file__).resolve().parents[1] / "data" / "mbpp.jsonl"
out.write_text("".join(json.dumps(r) + "\n" for r in rows))
print(f"Wrote {len(rows)} tasks to {out}")
