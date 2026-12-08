# context_test

Checks that a model can find information anywhere in a long prompt. This is test 2 in [`../README.md`](../README.md).

The prompt is filled to about 65% of the context with one-line Python helper functions, with three lines
`SECRET_<NAME> = <code>` hidden near the start, in the middle and near the end. The model is asked for the three
codes. Each run records codes found (out of 3), prompt tokens, output speed, GPU share and total time.

## Scripts

| File | What it does |
|---|---|
| `context_test.py` | Sends its own `num_ctx` (8k, 32k, 64k) with each request. Usage: `python3 context_test.py [model ...]` |
| `context_test_builtin.py` | Sends no `num_ctx`, so each model's built-in context is used (the way Claude Code's Ollama tool calls it). Fill sizes per model are in `ALL_MODELS`. Usage: `python3 context_test_builtin.py [model ...]` |
| `*.out` | Saved results of earlier runs. The tables in `../README.md` come from these. |

To test a new model copy, add it with its fill sizes to `ALL_MODELS` in `context_test_builtin.py`; the largest
size should equal its built-in context.

This is an easy test: each code is on its own clearly labelled line. It shows the model can see its whole
context, not that it reasons well across it.

## Needs

Ollama at `http://localhost:11434` (or set `OLLAMA_URL`) and `python3` (standard library only).
