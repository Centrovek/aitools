#!/usr/bin/env python3
"""One-line progress for a langtest run: Model m/M - Test t/T (task, language, attempt).
Usage: progress.py [runs] model ...   (the same arguments as langtest.py)"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from snippets import PREDICT

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
MODELS = sys.argv[2:] or ["gpt-oss:20b-8k", "gemma4:12b-it-qat-256k", "gemma4:e4b-128k"]
WRITE = ["Python", "JavaScript", "TypeScript", "Bash", "C", "C++", "Rust", "Ruby", "SQL (SQLite)"]
TESTS = [("write", l) for l in WRITE] + [("predict", l) for l in PREDICT]

done = set()
path = os.path.join(HERE, "results.jsonl")
if os.path.exists(path):
    for line in open(path):
        if line.strip():
            r = json.loads(line)
            if r["model"] in MODELS:
                done.add((r["model"], r["task"], r["lang"], r["run"]))

for mi, model in enumerate(MODELS, 1):
    for ti, (task, lang) in enumerate(TESTS, 1):
        for run in range(RUNS):
            if (model, task, lang, run) not in done:
                total = len(MODELS) * len(TESTS) * RUNS
                print(f"Model {mi}/{len(MODELS)} ({model}) - Test {ti}/{len(TESTS)} ({task} {lang}, "
                      f"attempt {run + 1}/{RUNS}) - {len(done)}/{total} results overall")
                sys.exit()
print(f"All {len(MODELS)} models done - {len(done)} results")
