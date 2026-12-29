"""Write data/sample_tasks.jsonl: small hand-written tasks for demos and tests."""
import json
from pathlib import Path

# (name, description, solution body, args, expected results)
T = [
 ("add", "Return the sum of a and b.", "def add(a, b):\n    return a + b", [(1, 2), (5, 5), (-1, 1)]),
 ("is_even", "Return True if n is even.", "def is_even(n):\n    return n % 2 == 0", [(4,), (7,), (0,)]),
 ("reverse_text", "Return the string reversed.", "def reverse_text(s):\n    return s[::-1]", [("abc",), ("",), ("level",)]),
 ("factorial", "Return n factorial for n >= 0.", "def factorial(n):\n    r = 1\n    for i in range(2, n + 1):\n        r *= i\n    return r", [(4,), (0,), (6,)]),
 ("count_vowels", "Count the vowels in a string, ignoring case.", "def count_vowels(s):\n    return sum(c in 'aeiou' for c in s.lower())", [("hello",), ("SKY",), ("AEiou",)]),
 ("max_of_list", "Return the largest number in a non-empty list.", "def max_of_list(x):\n    return max(x)", [([1, 9, 3],), ([-5, -2],), ([7],)]),
 ("is_palindrome", "Return True if s is a palindrome, ignoring case and spaces.", "def is_palindrome(s):\n    t = s.replace(' ', '').lower()\n    return t == t[::-1]", [("Never odd or even",), ("abc",), ("Aa",)]),
 ("fib", "Return the n-th Fibonacci number, with fib(0)=0.", "def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a", [(7,), (0,), (12,)]),
 ("unique", "Remove duplicates from a list, keeping the first occurrence order.", "def unique(x):\n    return list(dict.fromkeys(x))", [([3, 1, 3, 2],), ([],), ([1, 1],)]),
 ("flatten", "Flatten a list of lists by one level.", "def flatten(x):\n    return [i for s in x for i in s]", [([[1], [2, 3]],), ([],), ([[], [4]],)]),
 ("gcd", "Return the greatest common divisor of two positive integers.", "def gcd(a, b):\n    while b:\n        a, b = b, a % b\n    return a", [(12, 18), (7, 3), (100, 75)]),
 ("word_count", "Return a dict mapping each word to how often it appears.", "def word_count(s):\n    r = {}\n    for w in s.split():\n        r[w] = r.get(w, 0) + 1\n    return r", [("a b a",), ("",), ("x x x",)]),
]

rows = []
for name, text, code, inputs in T:
    scope = {}
    exec(code, scope)  # our own trusted solutions above
    tests = [f"assert {name}({', '.join(map(repr, a))}) == {scope[name](*a)!r}" for a in inputs]
    rows.append({"task_id": name, "entry_point": name, "prompt": text, "imports": [],
                 "visible_tests": tests[:1], "hidden_tests": tests[1:], "reference": code})

out = Path(__file__).resolve().parents[1] / "data" / "sample_tasks.jsonl"
out.write_text("".join(json.dumps(r) + "\n" for r in rows))
print(f"Wrote {len(rows)} tasks to {out}")
