# models

Restores the benchmarked Ollama models, including the copies with a larger context built in.

Ollama's default context on a card with less than 24 GB is 4096 tokens, and Claude Code's Ollama tool can't
change it per request. So each model gets a copy with the largest context that still fits fully on the GPU
(found with `../gpu_fit/`), set in a Modelfile.

| Copy | Built from | Context |
|---|---|---|
| `gemma4:26b-a4b-iq3s-30k` | `hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S` | 30,720 |
| `gpt-oss:20b-8k` | `gpt-oss:20b` | 8,192 |
| `gemma4:12b-it-qat-256k` | `gemma4:12b-it-qat` | 262,144 |
| `gemma4:e4b-128k` | `gemma4:e4b` | 131,072 |

## Usage

```bash
./setup_models.sh                    # all four (about 39 GB of downloads)
./setup_models.sh gemma4:26b-a4b-iq3s-30k gpt-oss:20b-8k   # only these
./setup_models.sh --dry-run          # show what it would do
```

It downloads any base model that's missing, then creates each copy from `modelfiles/`. Anything already
present is skipped, so it's safe to run again after an interruption. Models can be named by the copy's name or
the base model's.

## Adding a model

Save a Modelfile in `modelfiles/` (`FROM <model>` and `PARAMETER num_ctx <size>`), then add a line for it to
`MODELS` in `setup_models.sh`.

## Needs

Ollama, running. Check free disk space first: Ollama keeps models in `/var/lib/ollama` here.
