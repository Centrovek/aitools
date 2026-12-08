#!/usr/bin/env python3
"""Grade answers from a model that isn't served by Ollama (for example Claude), with the same checks as langtest.py.

1. Export the prompts:   python3 grade_external.py export prompts.json
2. Have the model answer each prompt on its own (closed book: no running code), saving a JSON object that maps
   each prompt's "id" to its full reply text. One file per attempt.
3. Grade:                 python3 grade_external.py grade "<model name>" answers_1.json [answers_2.json ...]
   Results are appended to results_external.jsonl, in the same format as results.jsonl.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv, sys.argv = sys.argv, ["langtest.py"]   # langtest reads sys.argv at import time
import langtest as L
sys.argv = _argv
from snippets import PREDICT

OUT = os.path.join(HERE, "results_external.jsonl")

def prompts():
    items = []
    for lang in list(L.SIGS) + ["SQL (SQLite)"]:
        items.append({"id": f"write|{lang}", "prompt": L.SQL_PROMPT if lang == "SQL (SQLite)" else L.write_prompt(lang)})
    for lang, (tag, src) in PREDICT.items():
        items.append({"id": f"predict|{lang}", "prompt": L.predict_prompt(lang, tag, src)})
    return items

def grade(model, files):
    expected = {lang: L.norm(L.expected_output(lang, src)) for lang, (tag, src) in PREDICT.items()}
    out = open(OUT, "a")
    for run, path in enumerate(files):
        answers = json.load(open(path))
        for item in prompts():
            task, lang = item["id"].split("|", 1)
            reply = answers.get(item["id"])
            if reply is None:
                print(f"missing answer: {item['id']} in {path}")
                continue
            if task == "write":
                score, err = L.grade_sql(reply) if lang == "SQL (SQLite)" else L.grade_write(lang, reply)
                total = 1 if lang == "SQL (SQLite)" else len(L.CASES)
                rec = dict(model=model, task="write", lang=lang, run=run, score=score, total=total, err=err,
                           secs=None, reply=reply)
                print(f"{model:28} write   {lang:15} run{run} {score}/{total} {err[:80]}")
            else:
                got = L.norm(L.code_block(reply))
                exact, lz = got == expected[lang], L.loose(got) == L.loose(expected[lang])
                rec = dict(model=model, task="predict", lang=lang, run=run, exact=exact, loose=lz, secs=None,
                           expected=expected[lang], got=got, reply=reply)
                print(f"{model:28} predict {lang:15} run{run} exact={exact} loose={lz}")
            out.write(json.dumps(rec) + "\n")

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "export":
        json.dump(prompts(), open(sys.argv[2], "w"), indent=1)
        print(f"wrote {len(prompts())} prompts to {sys.argv[2]}")
    elif len(sys.argv) >= 4 and sys.argv[1] == "grade":
        grade(sys.argv[2], sys.argv[3:])
    else:
        print(__doc__)
