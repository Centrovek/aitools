#!/usr/bin/env python3
"""Language test for local Ollama models: write-and-run tasks plus output prediction.
Usage: langtest.py [runs] [model ...]"""
import json, os, re, shutil, sqlite3, subprocess, sys, tempfile, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snippets import (PREDICT, GO_EXPECTED, KOTLIN_EXPECTED, BASIC_EXPECTED, POSTGRES_EXPECTED)

HOST = "http://localhost:11434"
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
MODELS = sys.argv[2:] or ["gpt-oss:20b-8k", "gemma4:12b-it-qat-256k"]
TSC = (os.environ.get("TSC") or shutil.which("tsc")
       or os.path.expanduser("~/Projects/cronmaster/node_modules/.bin/tsc"))
WORK = tempfile.mkdtemp(prefix="langtest-")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.jsonl")

def chat(model, prompt):
    body = {"model": model, "stream": False, "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(HOST + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["message"].get("content", ""), time.time() - t

def code_block(text):
    m = re.search(r"```[^\n]*\n(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip("\n")

def sh(cmd, inp=None, timeout=20):
    p = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr

# ---------- running source in each runnable language ----------
def run_source(lang, src):
    d = tempfile.mkdtemp(dir=WORK)
    f = lambda name: os.path.join(d, name)
    if lang == "Python":
        open(f("a.py"), "w").write(src); return sh(["python3", "-I", f("a.py")])
    if lang == "JavaScript":
        open(f("a.js"), "w").write(src); return sh(["node", f("a.js")])
    if lang == "TypeScript":
        open(f("a.ts"), "w").write(src)
        rc, o, e = sh([TSC, "--strict", "--target", "es2022", "--module", "commonjs", "--outDir", d, f("a.ts")], timeout=60)
        if rc: return rc, o, "tsc: " + o + e
        return sh(["node", f("a.js")])
    if lang == "Bash":
        open(f("a.sh"), "w").write(src); return sh(["bash", f("a.sh")])
    if lang in ("C", "C++"):
        ext, cc = ("c", ["gcc", "-std=c17"]) if lang == "C" else ("cpp", ["g++", "-std=c++20"])
        open(f("a." + ext), "w").write(src)
        rc, o, e = sh(cc + ["-w", "-o", f("a.out"), f("a." + ext), "-lm"], timeout=60)
        return (rc, o, "compile: " + e) if rc else sh([f("a.out")])
    if lang == "Rust":
        open(f("a.rs"), "w").write(src)
        rc, o, e = sh(["rustc", "--edition", "2021", "-A", "warnings", "-o", f("a.out"), f("a.rs")], timeout=120)
        return (rc, o, "compile: " + e) if rc else sh([f("a.out")])
    if lang == "Ruby":
        open(f("a.rb"), "w").write(src); return sh(["ruby", f("a.rb")])
    if lang == "SQL (SQLite)":
        return sh(["sqlite3", ":memory:"], inp=src)
    raise ValueError(lang)

def norm(s):  # exact match, ignoring trailing whitespace and blank edge lines
    return "\n".join(l.rstrip() for l in s.strip("\n").splitlines()).strip("\n")
def loose(s):  # whitespace-insensitive
    return re.sub(r"\s+", " ", s).strip()

# ---------- prediction task ----------
FIXED = {"Go": GO_EXPECTED, "Kotlin": KOTLIN_EXPECTED, "BASIC (QBasic)": BASIC_EXPECTED, "PostgreSQL": POSTGRES_EXPECTED}
def expected_output(lang, src):
    if lang in FIXED: return FIXED[lang]
    rc, o, e = run_source(lang, src)
    assert rc == 0, f"reference {lang} failed: {e}"
    return o

NOTES = {"SQL (SQLite)": " Run in the sqlite3 command-line shell with default settings (list mode, '|' separator, NULL shown as empty).",
         "PostgreSQL": " Run with `psql -At` (unaligned, tuples only, '|' separator), PostgreSQL 17.",
         "BASIC (QBasic)": " Run in QBasic / QB64, keeping PRINT's exact spacing."}
def predict_prompt(lang, tag, src):
    return (f"What exactly does this {lang} program print?{NOTES.get(lang, '')}\n\n```{tag}\n{src.strip()}\n```\n\n"
            "Reply with only the exact output inside one fenced code block, nothing else.")

# ---------- write task ----------
CASES = [("1h30m15s", 5415), ("45s", 45), ("2h", 7200), ("90m", 5400), ("1h5s", 3605), ("0s", 0),
         ("007s", 7), ("", -1), ("1x", -1), ("m5", -1), ("5m1h", -1), ("1h1h", -1), ("h", -1),
         ("10", -1), ("1h 5m", -1), ("-5s", -1)]
SPEC = ("A duration string looks like \"1h30m15s\", \"45s\", \"2h\", \"90m\" or \"1h5s\": each part is one or more "
        "ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, "
        "and at least one part is present. Return the total number of seconds. If the string is empty or breaks any "
        "rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.")
SIGS = {"Python": "def parse_duration(s: str) -> int", "JavaScript": "function parseDuration(s)",
        "TypeScript": "function parseDuration(s: string): number",
        "Bash": "a Bash function parse_duration that takes the string as $1 and prints the result to stdout",
        "C": "int parse_duration(const char *s)", "C++": "long parse_duration(const std::string& s)",
        "Rust": "fn parse_duration(s: &str) -> i64", "Ruby": "def parse_duration(s)"}
def j(s): return json.dumps(s)
def harness(lang, code):
    if lang == "Python":
        return code + "\n\nfor c in %s:\n    print(parse_duration(c))\n" % j([c for c, _ in CASES])
    if lang in ("JavaScript", "TypeScript"):
        return code + "\n\nfor (const c of %s) console.log(parseDuration(c));\n" % j([c for c, _ in CASES])
    if lang == "Bash":
        return code + "\n\n" + "".join("parse_duration %s\n" % ("'" + c + "'") for c, _ in CASES)
    if lang == "C":
        arr = ", ".join(j(c) for c, _ in CASES)
        return "#include <stdio.h>\n" + code + "\nint main(void){const char *cs[]={%s};for(int i=0;i<%d;i++)printf(\"%%d\\n\",parse_duration(cs[i]));return 0;}\n" % (arr, len(CASES))
    if lang == "C++":
        arr = ", ".join(j(c) for c, _ in CASES)
        return "#include <iostream>\n#include <string>\n" + code + "\nint main(){const char *cs[]={%s};for(auto c:cs)std::cout<<parse_duration(std::string(c))<<\"\\n\";}\n" % arr
    if lang == "Rust":
        arr = ", ".join(j(c) for c, _ in CASES)
        return code + "\n\nfn main() { for c in [%s] { println!(\"{}\", parse_duration(c)); } }\n" % arr
    if lang == "Ruby":
        return code + "\n\n%s.each { |c| puts parse_duration(c) }\n" % j([c for c, _ in CASES])
def write_prompt(lang):
    return (f"Write {SIGS[lang]} in {lang}.\n\n{SPEC}\n\nStandard library only. Do not include a main function, "
            "tests, exports or example usage. Reply with only the code in one fenced code block.")
def grade_write(lang, reply):
    code = code_block(reply)
    if lang in ("C", "C++", "Rust"):  # drop any main the model added anyway
        code = re.sub(r"\n(int|fn)\s+main\s*\(.*", "", code, flags=re.S)
    try:
        rc, o, e = run_source(lang, harness(lang, code))
    except subprocess.TimeoutExpired:
        return 0, "timeout"
    got = o.split("\n")
    passed = sum(1 for i, (_, want) in enumerate(CASES) if i < len(got) and got[i].strip() == str(want))
    return passed, ("" if rc == 0 else e.strip()[:300])

# ---------- SQL write task ----------
SQL_DATA = [(1, 'ann', 50, '2025-01-10'), (2, 'ann', 60, '2025-03-01'), (3, 'bob', 200, '2024-12-31'),
            (4, 'bob', 30, '2025-02-02'), (5, 'cat', 120, '2025-06-15'), (6, 'dan', 80, '2025-07-01'),
            (7, 'dan', 30.5, '2025-12-31'), (8, 'eve', 110, '2026-01-01'), (9, 'cat', -10, '2025-08-08'),
            (10, 'fay', 110, '2025-05-05')]
SQL_REF = ("SELECT customer, COUNT(*), SUM(amount) FROM orders WHERE created_at >= '2025-01-01' AND created_at < '2026-01-01' "
           "GROUP BY customer HAVING SUM(amount) > 100 ORDER BY SUM(amount) DESC, customer")
SQL_PROMPT = ("SQLite table: orders(id INTEGER, customer TEXT, amount REAL, created_at TEXT) where created_at is "
              "'YYYY-MM-DD'. Write one query returning customer, order_count, total_amount for orders created in 2025, "
              "only for customers whose 2025 total is greater than 100, sorted by total_amount descending then "
              "customer ascending. Reply with only the SQL in one fenced code block.")
def sql_rows(q):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders(id INTEGER, customer TEXT, amount REAL, created_at TEXT)")
    db.executemany("INSERT INTO orders VALUES (?,?,?,?)", SQL_DATA)
    return [tuple(round(v, 2) if isinstance(v, float) else v for v in r) for r in db.execute(q).fetchall()]
def grade_sql(reply):
    try:
        got = sql_rows(code_block(reply).strip().rstrip(";"))
    except Exception as e:
        return 0, str(e)[:200]
    want = sql_rows(SQL_REF)
    return (1 if got == want else 0), ("" if got == want else f"got {got}")

# ---------- main ----------
def main():
    expected = {lang: norm(expected_output(lang, src)) for lang, (tag, src) in PREDICT.items()}
    # Resume: skip any (model, task, language, run) already saved in results.jsonl.
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            if line.strip():
                r = json.loads(line)
                done.add((r["model"], r["task"], r["lang"], r["run"]))
    if done:
        print(f"resuming: {len(done)} results already saved, skipping those", flush=True)
    out = open(OUT, "a")
    for model in MODELS:
        for lang in list(SIGS) + ["SQL (SQLite)"]:
            for run in range(RUNS):
                if (model, "write", lang, run) in done:
                    continue
                if lang == "SQL (SQLite)":
                    reply, secs = chat(model, SQL_PROMPT); score, err = grade_sql(reply); total = 1
                else:
                    reply, secs = chat(model, write_prompt(lang)); score, err = grade_write(lang, reply); total = len(CASES)
                rec = dict(model=model, task="write", lang=lang, run=run, score=score, total=total, err=err, secs=round(secs, 1), reply=reply)
                out.write(json.dumps(rec) + "\n"); out.flush()
                print(f"{model:24} write   {lang:15} run{run} {score}/{total} {secs:5.1f}s {err[:80]}", flush=True)
        for lang, (tag, src) in PREDICT.items():
            for run in range(RUNS):
                if (model, "predict", lang, run) in done:
                    continue
                reply, secs = chat(model, predict_prompt(lang, tag, src))
                got = norm(code_block(reply))
                exact, lz = got == expected[lang], loose(got) == loose(expected[lang])
                rec = dict(model=model, task="predict", lang=lang, run=run, exact=exact, loose=lz, secs=round(secs, 1),
                           expected=expected[lang], got=got)
                out.write(json.dumps(rec) + "\n"); out.flush()
                print(f"{model:24} predict {lang:15} run{run} exact={exact} loose={lz} {secs:5.1f}s", flush=True)

if __name__ == "__main__":
    if os.environ.get("SELFTEST"):
        for lang, (tag, src) in PREDICT.items():
            print(f"--- {lang}\n{norm(expected_output(lang, src))}")
        print("--- SQL reference rows:", sql_rows(SQL_REF))
    else:
        main()
