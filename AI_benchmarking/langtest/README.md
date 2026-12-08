# langtest

Language test for local models: can they write working code, and can they predict what code prints?
This is test 3 in [`../README.md`](../README.md), where the results and each model's mistakes are written up.

- **Write and run:** the model writes `parse_duration` in Python, JavaScript, TypeScript, Bash, C, C++, Rust and
  Ruby, plus a SQLite reporting query. Each answer is compiled or run against 16 hidden test cases.
- **Predict the output:** the model reads a short program in each of 13 languages (the 9 above plus Go, Kotlin,
  QBasic and PostgreSQL) and says exactly what it prints. Graded exact, and loose (ignoring whitespace).

## Usage

```bash
python3 langtest.py [runs] [model ...]      # e.g. python3 langtest.py 3 gemma4:26b-a4b-iq3s-30k
python3 progress.py [runs] [model ...]      # one line of progress for a running test (same arguments)
```

Results are appended to `results.jsonl`, so earlier models stay for comparison. If a run stops, the same
command picks up where it left off.

## Files

| File | What it is |
|---|---|
| `langtest.py` | The test: prompts, running the code, grading. |
| `snippets.py` | The prediction programs and their expected output. Go, Kotlin, BASIC and PostgreSQL aren't installed here, so their expected output was worked out by hand. |
| `progress.py` | Prints "Model m/M - Test t/22 - …" for a running test. |
| `grade_external.py` | Grades a model that isn't in Ollama (for example Claude): `export prompts.json`, have the model answer each prompt, then `grade "<model>" answers_1.json …`. Results go to `results_external.jsonl`. |
| `results.jsonl`, `results_external.jsonl`, `run.log` | Raw results and the run log. |
| `transcript_gpt-oss-20b-8k.md` | Readable prompts and answers for gpt-oss. |
| `queue_default_ctx.sh` | One-off (2026-12-05): waited for a run to finish, then tested gemma4:12b-it-qat at Ollama's default context. |

## Needs

Ollama, `python3`, and for the write test: `node`, `tsc` (on PATH, or set `TSC=/path/to/tsc`), `bash`, `gcc`,
`g++`, `rustc`, `ruby` and `sqlite3`.
