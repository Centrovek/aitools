# AI benchmarking: local Ollama models as Claude Code helpers

Tests for picking local models that Claude Code can call through the Ollama MCP server, for second
opinions, log triage and small coding tasks. They measure the same things on every model, so a new
model can be dropped in and compared with the results below.

## Goals

A helper model is useful when it:

1. **Runs entirely on the GPU** at its working context size. Spilling to system RAM slows it down sharply.
2. **Finds information anywhere in its context**: at the start, middle and end of a long prompt.
3. **Is fast enough** to call often (output tokens per second, and total time for a full prompt).
4. **Knows the languages used in my projects**: it writes code that runs and passes tests, and it
   predicts what tricky code prints.

## Test machine

| Part | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 5070 Ti, 16 GB (16,303 MiB) |
| GPU memory used by the desktop, browser and Steam | about 2.2 GB, so roughly 13.8 GB is free for a model |
| Ollama | 0.40.19, system service (`ollama.service`), llama.cpp runner, flash attention auto |
| Client | Claude Code with the `ollama-mcp` MCP server (`npx -y ollama-mcp`) |

Results depend on the free GPU memory. Close games and other GPU-heavy apps before testing, and note
the idle usage (`nvidia-smi --query-gpu=memory.used --format=csv`) with your results.

## Folder layout

| Path | What it is |
|---|---|
| `context_test/context_test.py` | Recall test. Sends its own `num_ctx` (8k, 32k, 64k) with each request. |
| `context_test/context_test_builtin.py` | Same test without `num_ctx`, so each model's built-in context is used. |
| `context_test/*.out` | Results: base models and built-in copies (2026-12-04), gemma4:e4b-128k (2026-12-05). |
| `gpu_fit/gpu_fit.py` | Finds the largest `num_ctx` a model can use and still load fully on the GPU. |
| `models/` | `setup_models.sh` and the Modelfiles (`models/modelfiles/`) for the model copies with a built-in context size. |
| `langtest/langtest.py`, `langtest/snippets.py` | Language test: write-and-run tasks, plus output prediction. |
| `langtest/results.jsonl`, `langtest/run.log` | Raw results of the language test, including every model reply. |
| `langtest/grade_external.py`, `langtest/results_external.jsonl` | Grades answers from models outside Ollama (for example Claude), and their results. |
| `langtest/progress.py` | Prints one line of progress for a running language test. |
| `langtest/transcript_*.md` | Readable prompts and answers for each model. |
| `langtest/queue_default_ctx.sh` | One-off queue (2026-12-05) that ran gemma4:12b-it-qat at the default context after another run. |
| `usage/` | Logs local model calls made by Claude Code, and compares them with cloud usage (see "Usage tracking"). Install with `usage/install-usage-hook.sh`. |

## How to test a new model

1. **Pull it:** `ollama pull <model>`.
2. **Find its full-GPU context limit** (see test 1): `python3 gpu_fit/gpu_fit.py <model> <ctx that fits> <ctx that may not>`.
   Then **check the logs** as described below. Don't rely on the percentage in `ollama ps`.
3. **Make a copy with that context built in** (see `models/modelfiles/`), for example:
   ```
   FROM <model>
   PARAMETER num_ctx <limit>
   ```
   `ollama create <model>-<size> -f <file>`. Save the file in `models/modelfiles/` and add it to the list in
   `models/setup_models.sh`, so the model can be restored later. Add the copy with its fill sizes to `ALL_MODELS` in
   `context_test/context_test_builtin.py`. The MCP server doesn't pass `num_ctx` on, so the context
   size has to be built into the model.
4. **Run the recall test** (test 2): `python3 context_test/context_test_builtin.py <model-copy>`.
5. **Run the language test** (test 3): `python3 langtest/langtest.py 3 <model-copy>`. It appends to
   `langtest/results.jsonl`, so earlier models stay in the file for comparison. You can stop it and
   resume it later by running the same command again.
6. **Add a row** to each results table below, with the date and the idle GPU memory.

## Test 1: full-GPU context limit (`gpu_fit.py`)

**Method:** unload every model, load the model with only `num_ctx` set (no prompt), and read
`/api/ps`. A binary search, in steps of 1024, finds the largest `num_ctx` that still reports full
GPU use.

**Important: the "% on GPU" figure is misleading.** llama.cpp always keeps the token-embedding table in
system RAM (about 1.1 GB for gpt-oss, about 0.8 GB for gemma4). That costs almost nothing, because it's only
used to look up input tokens, yet Ollama counts it for some models and not others: gpt-oss showed about 91%
while fully loaded. Check the logs instead:

```bash
journalctl -u ollama --since "-2 min" --no-pager | grep -E "offloaded|model buffer size"
```

- **Fully on GPU:** every layer is offloaded (`offloaded N/N layers`), and the only `CPU_Mapped model buffer`
  is the fixed embedding-table one (the same size at every context).
- **Spilling:** extra `CPU_Mapped model buffer` lines appear (for gpt-oss, chunks of 135–270 MiB), and the
  `CUDA0 model buffer` shrinks. Ollama has moved weights off the GPU to make room for the context memory (KV cache).

Repeat the load a couple of times near the limit, because free GPU memory changes from moment to moment.

| Date | Model | Full-GPU `num_ctx` | Model maximum | Notes |
|---|---|---|---|---|
| 2026-12-04 | gpt-oss:20b | 8192 (9216 fits sometimes) | 131072 | Weights spill above ~9k: 1.3 GB moved off the GPU at 32k, 3.1 GB at 128k |
| 2026-12-04 | gemma4:12b-it-qat | 262144 | 262144 | Only 8 of 48 layers keep the full context. Uses about 12.2 GB at 256k |
| 2026-12-05 | gemma4:e4b | 131072 | 131072 | 43/43 layers on GPU, about 6.9 GB in use at 128k. A fixed 2.2 GB per-layer embedding table plus a 0.5 GB token-embedding table stay in system RAM at every context (by design). `ollama ps` reports a size of only 0.4 GB, which is wrong. |
| 2026-12-05 | gemma4 26B-A4B MoE, unsloth UD-IQ3_S (`hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S`) | 31744 (copy uses 30720 for margin) | 262144 | 31/31 layers and all 128 experts on GPU up to 31744. From 32768, a 142 MB block of expert weights moves to system RAM. About 11.1 GiB loaded. The official Ollama builds (14.4 GB or more of weights) don't fit. |

## Test 2: context recall (`context_test.py`)

**Method:** builds a prompt of repeated one-line Python helper functions that fills about 65% of the
context (estimated at 4 characters per token), and hides three lines `SECRET_<NAME> = <code>` near the
start, in the middle and near the end. Then it asks for the three values.

**Recorded:** the context requested and loaded, prompt tokens, codes found (out of 3), output tokens per
second, share on the GPU (from `/api/ps`, see the note above) and total seconds.

**Limitation:** this is an easy test. Each code sits on its own clearly labelled line. It shows the model
can see its whole context, not that it reasons well across it.

| Date | Model | Context | Prompt tokens | Found | Tokens/s | Seconds |
|---|---|---|---|---|---|---|
| 2026-12-04 | gpt-oss:20b | 8k | 5,278 | 3/3 | 132.0 | 4 |
| 2026-12-04 | gpt-oss:20b | 32k (spilling) | 21,233 | 3/3 | 94.1 | 10 |
| 2026-12-04 | gpt-oss:20b | 64k (spilling) | 44,356 | 3/3 | 72.1 | 17 |
| 2026-12-04 | gemma4:12b-it-qat | 8k | 6,535 | 3/3 | 68.7 | 8 |
| 2026-12-04 | gemma4:12b-it-qat | 32k | 27,055 | 3/3 | 67.9 | 15 |
| 2026-12-04 | gemma4:12b-it-qat | 64k | 56,263 | 3/3 | 63.9 | 30 |
| 2026-12-04 | gpt-oss:20b-8k (built in) | 8k | 5,278 | 3/3 | 130.0 | 4 |
| 2026-12-04 | gemma4:12b-it-qat-256k (built in) | 256k, filled to 64k | 56,263 | 3/3 | 66.6 | 28 |
| 2026-12-04 | gemma4:12b-it-qat-256k (built in) | 256k, filled to 128k | 114,679 | 3/3 | 58.8 | 71 |
| 2026-12-04 | gemma4:12b-it-qat-256k (built in) | 256k, filled to 256k | 231,511 | 3/3 | 50.7 | 203 |
| 2026-12-05 | gemma4:e4b-128k (built in) | 128k, filled to 32k | 27,055 | 3/3 | 268.4 | 6 |
| 2026-12-05 | gemma4:e4b-128k (built in) | 128k, filled to 64k | 56,263 | 3/3 | 236.5 | 8 |
| 2026-12-05 | gemma4:e4b-128k (built in) | 128k, filled to 128k | 114,679 | 3/3 | 158.7 | 20 |
| 2026-12-05 | gemma4:12b-it-qat (Ollama default context) | 4k | 3,191 | 3/3 | 92.9 | 7 |
| 2026-12-05 | gemma4:26b-a4b-iq3s-30k (built in) | 30k, filled to 8k | 6,535 | 3/3 | 166.8 | 6 |
| 2026-12-05 | gemma4:26b-a4b-iq3s-30k (built in) | 30k, filled to 16k | 13,223 | 3/3 | 162.5 | 4 |
| 2026-12-05 | gemma4:26b-a4b-iq3s-30k (built in) | 30k, filled to 30k | 25,231 | 3/3 | 155.2 | 6 |

## Test 3: languages (`langtest.py`)

The languages are the ones my projects use (found by file extension under `~/Projects`), plus a few common ones.

| Language | Why it's included | Write-and-run test | Output prediction |
|---|---|---|---|
| TypeScript (incl. React/TSX) | cronmaster | yes (`tsc --strict`, then Node) | yes |
| JavaScript | 3/3 | 1/3 / 1/3 | 3/3 | 0/3 / 0/3 | 3/3 | 0/3 / 0/3 |
| Go | no write test | 2/3 / 2/3 | no write test | 3/3 / 3/3 | no write test | 0/3 / 0/3 |
| Kotlin | no write test | 2/3 / 2/3 | no write test | 3/3 / 3/3 | no write test | 3/3 / 3/3 |
| Bash | 3/3 | 2/3 / 3/3 | 3/3 | 2/3 / 2/3 | 1/3 | 0/3 / 0/3 |
| Python | 3/3 | 1/3 / 1/3 | 3/3 | 3/3 / 3/3 | 3/3 | 1/3 / 1/3 |
| Rust | 3/3 | 3/3 / 3/3 | 3/3 | 3/3 / 3/3 | 1/3 | 2/3 / 2/3 |
| BASIC (QBasic dialect) | requested | no (no interpreter) | yes, expected output worked out by hand |
| PostgreSQL | no write test | 0/3 / 0/3 | no write test | 0/3 / 0/3 | no write test | 0/3 / 0/3 |
| SQL (SQLite) | 3/3 | 0/3 / 0/3 | 3/3 | 3/3 / 3/3 | 3/3 | 0/3 / 0/3 |
| C, C++, Ruby | common, and installed | yes | yes |

**Write task:** implement a duration parser in the language (`"1h30m15s"` → 5415). It has strict rules:
units `h`, `m`, `s`, each used at most once and in that order; digits only; `-1` for anything invalid.
The harness adds 16 hidden test cases (valid inputs, plus empty, unknown unit, wrong order, repeated unit,
spaces, sign and missing unit) and runs the result. The score is the number of cases passed out of 16.
The SQL version is a reporting query over a small `orders` table, with year boundaries, a negative amount
and a four-way tie in the sort. It scores 1 if the rows match exactly, otherwise 0.

**Predict task:** a short program full of language quirks (default arguments, integer division and modulo
signs, string length vs character count, Go's deferred calls, BASIC's `PRINT` spacing, PostgreSQL's
operator precedence and numeric scale). The model must give the exact output.
- **Exact:** matches after ignoring trailing spaces.
- **Loose:** matches after ignoring all whitespace differences.

Expected outputs come from running the snippet, except for Go, Kotlin, BASIC and PostgreSQL, which are
fixed in `snippets.py`.

**Settings:** 3 attempts per task, default sampling (no temperature set), one prompt per attempt, no
system prompt. The first fenced code block in the reply is graded.

**Harness check:** before the first run, a correct solution in each runnable language scored 16/16,
the reference query passed, and every reference snippet ran. If you edit a task, check it again the same way.

**Stopping and resuming:** stop the test at any point with Ctrl+C. Run the same command again and it
skips every result already saved in `results.jsonl`, continuing with what's missing. A prompt that was
in progress when you stopped is rerun.

**Results** (attempts passing out of 3; write = attempts scoring 16/16, predict = exact / loose):

*2026-12-05: gpt-oss:20b-8k, gemma4:12b-it-qat-256k and gemma4:e4b-128k complete.*

| Language | gpt-oss:20b-8k write | gpt-oss:20b-8k predict | gemma4:12b-it-qat-256k write | gemma4:12b-it-qat-256k predict | gemma4:e4b-128k write | gemma4:e4b-128k predict |
|---|---|---|---|---|---|---|
| Python | 3/3 | 1/3 / 1/3 | | | | |
| JavaScript | 3/3 | 1/3 / 1/3 | | | | |
| TypeScript | 3/3 | 2/3 / 2/3 | 3/3 | 2/3 / 2/3 | 1/3 | 0/3 / 0/3 |
| Bash | 3/3 | 2/3 / 3/3 | | | | |
| C | 3/3 | 3/3 / 3/3 | 3/3 | 1/3 / 3/3 | 0/3 | 0/3 / 2/3 |
| C++ | 3/3 | 2/3 / 3/3 | 3/3 | 1/3 / 2/3 | 1/3 | 2/3 / 2/3 |
| Rust | 3/3 | 3/3 / 3/3 | | | | |
| Ruby | 3/3 | 3/3 / 3/3 | 3/3 | 2/3 / 3/3 | 1/3 | 0/3 / 0/3 |
| SQL (SQLite) | 3/3 | 0/3 / 0/3 | | | | |
| Go | no write test | 2/3 / 2/3 | no write test | | no write test | |
| Kotlin | no write test | 2/3 / 2/3 | no write test | | no write test | |
| BASIC (QBasic) | no write test | 0/3 / 0/3 | no write test | 0/3 / 0/3 | no write test | 0/3 / 0/3 |
| PostgreSQL | no write test | 0/3 / 0/3 | no write test | | no write test | |
| **Total** | **27/27** | **21/39 / 23/39** | **27/27** | **23/39 / 27/39** | **14/27** | **8/39 / 10/39** |
| Average time per prompt | 14 s | 13 s | 60 s (both tasks) | | 5 s (both tasks) | |

**What gpt-oss:20b-8k got wrong** (every predict miss; none came from a wrong expected output):

| Language | Attempt | Mistake | Kind |
|---|---|---|---|
| Python | 2 | `{1: "a", True: "b"}` printed as `{True: 'b'}`. `1 == True`, so the first key is kept and the last value wins: `{1: 'b'}`. | Language rule |
| Python | 3 | `round(2.5)` and `round(3.5)` printed as `2.0 4.0`. `round()` with one argument returns an int: `2 4`. | Language rule |
| JavaScript | 1 | `for (const i in [7, 8, 9]) s += i` gave `012`. `s` starts as the number 0, and the keys are strings: `"0012"`. | Language rule |
| JavaScript | 1, 3 | `[1]` where Node prints `[ 1 ]`. | Runtime formatting (harsh) |
| TypeScript | 3 | Left a `private` field out of `JSON.stringify`. `private` only exists at compile time, so the field is still there. | Language rule |
| Bash | 3 | Joined two `echo` outputs onto one line. | Whitespace only |
| C++ | 1 | Put `4` on its own line. | Whitespace only |
| SQLite | 1–3 | `AVG(x)` printed as `2`. SQLite returns a real number: `2.0`. | Engine output |
| SQLite | 1, 3 | `7/2` as `3.5`. Both operands are integers, so it's integer division: `3`. | Engine rule |
| Go | 3 | Ran `defer fmt.Println("deferred")` before the loop's deferred calls. Defers run last-in, first-out, so the loop's run first: `2 1 0 deferred`. | Language rule |
| Kotlin | 1 | `"kotlin".substring(1, 3)` as `"ol"`. The end index is exclusive: `"ot"`. | Language rule |
| BASIC | 1–3 | Left out QBasic's spacing: numbers print with a leading space (or `-`) and a trailing space, so ` 1  4  9`, not `149`. | Language rule |
| PostgreSQL | 1–3 | `7/2.0` as `3.5`. PostgreSQL numeric division shows `3.5000000000000000`. | Engine output |
| PostgreSQL | 1, 2 | Sorted NULL last in `ORDER BY x DESC`. PostgreSQL treats NULL as larger than every value, so it comes first in a descending sort. | Engine rule |
| PostgreSQL | 2 | `round(-2.5)` as `-2`. Numeric rounds half away from zero: `-3`. | Engine rule |
| PostgreSQL | 3 | `-7 % 3` as `2` (it's `-1`). `2^10` as `8` (it's `1024`): it treated `^` as XOR, the C meaning, where PostgreSQL uses it for powers. | Engine rule |

**Summary for gpt-oss:20b-8k:** it writes correct code reliably in all 9 runnable languages, including
every edge case of the strict parser spec. Its predictions are strong for C, Rust and Ruby, and mostly right
for Go, Kotlin, TypeScript, Bash and C++. It's weakest on exact database output (SQLite and PostgreSQL number
formatting, NULL ordering) and on QBasic's print spacing. Check its claims about SQL results by running them.

**What the gemma models got wrong** (all checked against the expected outputs; the expected outputs held up):

- **Both gemmas, PostgreSQL:** wrote `7/2.0` as `3.5` (PostgreSQL shows `3.5000000000000000`), and put NULL last
  in a descending sort (PostgreSQL puts it first). gemma 12b also printed booleans as `true` (`psql` prints `t`)
  and twice read `2^10` as XOR (`8`). gemma4:e4b put quotes around text values, and printed `TRUE|UNKNOWN`
  or `NULL|NULL` for the boolean line.
- **Both gemmas, BASIC:** left out QBasic's leading space before positive numbers, and said `INT(-2.5)` is
  `-2` (`INT` rounds down: `-3`). gemma4:e4b also added spaces around `;`-joined strings.
- **Both gemmas, JavaScript:** wrote `[1]` where Node prints `[ 1 ]` (harsh, as for gpt-oss). They also missed
  the `"0012"` concatenation: gemma 12b wrote `012`, and gemma4:e4b wrote `12` or `3`.
- **gemma 12b** was otherwise strong: perfect on Python, Rust, SQLite, Go and Kotlin, and the best local model
  at predicting output.
- **gemma4:e4b, write task:** passed all 16 tests only 14 times in 27. It was fine in Python, JavaScript and SQLite,
  but missed edge cases elsewhere (Bash 9/16 twice, Ruby 9/16) and twice failed to compile (a TypeScript regex
  syntax error, and a C type error).

**Summary across the local models:** gemma 12b is the most accurate but slow (about 1 minute a prompt, mostly
hidden reasoning). gpt-oss is the best balance: equally reliable at writing code, slightly worse at predicting
output, and 4× faster. gemma4:e4b is about 3× faster again, but too unreliable for code you'd trust without
running. Use it only where its output gets checked anyway. None of the local models can be trusted on exact
database output or QBasic spacing.

### Default context: gemma4:12b-it-qat with no built-in `num_ctx` (2026-12-05)

The same model as gemma4:12b-it-qat-256k, but left at Ollama's default context (4,096 on this GPU). This shows
what happens if a reasoning model is used without setting its context.

| Language | Write | Predict exact / loose | Empty answers (write, predict) |
|---|---|---|---|
| Python | 0/3 | 2/3 / 2/3 | 3, 0 |
| JavaScript | 0/3 | 0/3 / 0/3 | 3, 2 |
| TypeScript | 0/3 | 0/3 / 0/3 | 3, 1 |
| Bash | 0/3 | 0/3 / 0/3 | 3, 3 |
| C | 0/3 | 2/3 / 3/3 | 3, 0 |
| C++ | 0/3 | 0/3 / 0/3 | 3, 1 |
| Rust | 1/3 | 3/3 / 3/3 | 2, 0 |
| Ruby | 0/3 | 2/3 / 3/3 | 3, 0 |
| SQL (SQLite) | 3/3 | 1/3 / 1/3 | 0, 2 |
| Go | no write test | 1/3 / 1/3 | -, 2 |
| Kotlin | no write test | 3/3 / 3/3 | -, 0 |
| BASIC (QBasic) | no write test | 0/3 / 0/3 | -, 3 |
| PostgreSQL | no write test | 0/3 / 0/3 | -, 2 |
| **Total** | **4/27** | **14/39 / 16/39** | **23 of 27, 16 of 39** |

**39 of 66 answers were empty.** The model's hidden reasoning filled the whole 4,096-token context before it
wrote an answer, so Ollama stopped it with nothing to show. Each failed write attempt took almost exactly 41.8 s:
about 4,000 tokens at this model's speed. When it did answer, it was as good as the 256k copy (the one Rust
write attempt that fit scored 16/16). **With a reasoning model, always build in a context large enough for its
reasoning plus its answer.** Left at the default, it returns empty replies without any error. Total time 39 min.


### gemma4 26B-A4B MoE: gemma4:26b-a4b-iq3s-30k (2026-12-05)

The mixture-of-experts gemma (25.2B parameters, 8 of 128 experts active per token), as unsloth's 3-bit `UD-IQ3_S`
build from Hugging Face, with a built-in 30,720 context. Ollama lists no "thinking" capability for this build.

| Language | Write | Predict exact / loose |
|---|---|---|
| Python | 3/3 | 3/3 / 3/3 |
| JavaScript | 3/3 | 0/3 / 0/3 |
| TypeScript | 3/3 | 3/3 / 3/3 |
| Bash | 3/3 | 1/3 / 3/3 |
| C | 3/3 | 3/3 / 3/3 |
| C++ | 3/3 | 3/3 / 3/3 |
| Rust | 3/3 | 3/3 / 3/3 |
| Ruby | 3/3 | 2/3 / 2/3 |
| SQL (SQLite) | 3/3 | 3/3 / 3/3 |
| Go | no write test | 3/3 / 3/3 |
| Kotlin | no write test | 3/3 / 3/3 |
| BASIC (QBasic) | no write test | 0/3 / 0/3 |
| PostgreSQL | no write test | 0/3 / 0/3 |
| **Total** | **27/27** | **27/39 / 29/39** |

**What it got wrong:**
- **JavaScript (all 3):** `"012"` instead of `"0012"`. It was otherwise exactly right, and was the only local model to get Node's `[ 1 ]` formatting.
- **Bash (2):** joined two `echo` outputs onto one line. Right apart from whitespace.
- **Ruby (1):** said `-7 / 2` is `-3`. Ruby's integer division rounds down: `-4`.
- **BASIC (all 3):** left out QBasic's number spacing, but got `INT(-2.5) = -3` right, unlike the other gemmas.
- **PostgreSQL (all 3):** wrote `7/2.0` as `3.5`. Otherwise it was close. It's the only local model that got NULL ordering, `^` and `t` right. Twice it read `NULL = NULL IS NULL` the wrong way, the same slip Claude made once, and once it gave `round(-2.5)` as `-2`.

## Overall comparison (language test, 2026-12-05)

| Model | Write (of 27) | Predict exact (of 39) | Predict loose (of 39) | Total time | Per answer |
|---|---|---|---|---|---|
| Claude Opus 5.5 (closed book, hosted) | 27 | 37 | 37 | about 3 min | about 2.8 s |
| **gemma4:26b-a4b-iq3s-30k (MoE)** | **27** | **27** | **29** | **about 34 min** | **30.9 s** |
| gemma4:12b-it-qat-256k | 27 | 23 | 27 | about 66 min | 59.8 s |
| gpt-oss:20b-8k | 27 | 21 | 23 | about 15 min | 13.7 s |
| gemma4:e4b-128k | 14 | 8 | 10 | about 6 min | 5.1 s |
| gemma4:12b-it-qat (default 4k context) | 4 | 14 | 16 | about 39 min | 35.5 s |

**Recommendation for Claude Code helpers on this GPU:**
- **gemma4:26b-a4b-iq3s-30k** for the most accurate answers: it's the best local model in every category,
  takes about half the time of gemma 12b, and its 30k context is enough for reviews and log triage.
- **gpt-oss:20b-8k** when speed matters more: about 2× faster, and as reliable at writing code. It has the
  smallest context (8k).
- **gemma4:12b-it-qat-256k** for very long inputs (up to 256k tokens) that the others can't take.
- **Avoid** gemma4:e4b for code (too many wrong answers), and never run a reasoning model at Ollama's default context.

### Reference: Claude Opus 5.5, closed book (2026-12-05)

**Method:** three fresh Claude instances were started as Claude Code subagents, each without this project's
conversation or expected outputs. Each answered all 22 prompts once (one instance = one attempt), from
knowledge only: no running code, no web search. `grade_external.py` graded the answers with the same checks
as the Ollama models. Results are in `results_external.jsonl`. One instance tried once to save its answer file
with a shell command, which was blocked. No code was run.

| | Write | Predict exact | Predict loose |
|---|---|---|---|
| claude-opus-5-5 (closed book) | 27/27 | 37/39 | 37/39 |
| gpt-oss:20b-8k, for comparison | 27/27 | 21/39 | 23/39 |

### Time taken for the language test (66 answers per model)

Times are added up one after another, as if the attempts ran in sequence. The three Claude instances ran in
parallel, but here their times are summed. Ollama times are per request, from `secs` in `results.jsonl`
(which includes any hidden reasoning). Claude's time is each instance's total run time (80.7 s, 52.2 s and 53.9 s),
which also includes reading the prompts and writing the answer file.

| Model | Where it ran | Total | Per answer | Status |
|---|---|---|---|---|
| claude-opus-5-5 (closed book) | Anthropic's servers | about 3 min (187 s) | about 2.8 s | complete |
| gpt-oss:20b-8k | local GPU | about 15 min | 13.7 s | complete |
| gemma4:12b-it-qat-256k | local GPU | about 66 min | 59.8 s | complete (hidden reasoning makes the write tasks slow) |
| gemma4:e4b-128k | local GPU | about 6 min | 5.1 s | complete |
| gemma4:12b-it-qat (default 4k context) | local GPU | about 39 min | 35.5 s | complete (39 of 66 answers empty) |
| gemma4:26b-a4b-iq3s-30k (MoE) | local GPU | about 34 min | 30.9 s | complete |

The local and hosted times aren't directly comparable: Claude runs on data-center hardware, and the local
models on one 16 GB GPU. What the table does show is how long each option takes for the same work.

Claude's two misses:
- **PostgreSQL, attempt 1:** read `NULL = NULL IS NULL` as `NULL = (NULL IS NULL)`, which prints NULL. Since
  PostgreSQL 9.5, `IS` binds more loosely than `=`, so it's `(NULL = NULL) IS NULL`, which is `t`.
- **Ruby, attempt 2:** said `[nil, 1, false, 2].compact` drops `false`. It only drops `nil`: `[1, false, 2]`.

**Caveat:** the hand-worked expected outputs (Go, Kotlin, BASIC, PostgreSQL) were also written by Claude
Opus 5.5. If one of them is wrong, Claude could repeat the same mistake and still pass, so Claude's perfect
score on those four isn't independent evidence. Running the snippets on a real Go, Kotlin, QBasic and
PostgreSQL would settle it.

**Adding another hosted model:** `python3 langtest/grade_external.py export prompts.json`, have the model
answer each prompt separately (one answer file per attempt, mapping each prompt id to the full reply),
then run `python3 langtest/grade_external.py grade "<model name>" answers_1.json answers_2.json answers_3.json`.

## Open items

All planned tests are done (2026-12-05). Not done yet:
- **A real task:** have the chosen helper find a real bug from one of the repos, to check that the scores match real use.
- **Full transcripts:** `results.jsonl` keeps only the extracted answer for prediction tasks. Saving the full reply
  and the hidden reasoning would allow transcripts like `langtest/transcript_gpt-oss-20b-8k.md` for every model.
- **More write tests:** install Go, a JDK with `kotlinc`, PostgreSQL and a BASIC interpreter, so those languages
  get the write-and-run test too, and checked expected outputs instead of hand-worked ones.

## Usage tracking (local vs cloud)

- `usage/install-usage-hook.sh` adds a PostToolUse hook to `~/.claude/settings.json` on `ollama_chat` and
  `ollama_generate`. Each call Claude Code makes to a local model adds one line to `~/.claude/local-ai-usage.jsonl`:
  time, session, folder, model, characters in and out, estimated tokens (4 characters per token, since the Ollama
  MCP tool doesn't return real counts) and duration.
- `python3 usage/usage_report.py [days]` prints a table by day of cloud usage (real token counts from Claude Code's
  transcripts) next to local usage. Transcripts are deleted after 30 days by default, so cloud history only goes back that far.
- Details: [`usage/README.md`](usage/README.md).

## Restoring the models

`models/setup_models.sh` downloads the base models and recreates the versions with the larger context from
`models/modelfiles/`. Models already present are skipped, so it can be run again after an interruption. Name models
to set up only those, e.g. `models/setup_models.sh gemma4:26b-a4b-iq3s-30k gpt-oss:20b-8k`; `--dry-run` shows the steps
without running them. All four together need about 39 GB of disk.

## Requirements

- Ollama at `http://localhost:11434`, plus `python3` (standard library only).
- For the language test: `node`, `tsc` (on PATH, or set `TSC=/path/to/tsc`), `bash`, `gcc`, `g++`,
  `rustc`, `ruby` and `sqlite3`. Installing Go, a JDK with `kotlinc`, PostgreSQL and a BASIC interpreter
  (for example QB64 or bwBASIC) would let those languages get the write-and-run test too.
- `gpu_fit.py` reads `/api/ps`. Checking the logs needs `journalctl` access to `ollama.service`.
