# gpu_fit

Finds the largest context size (`num_ctx`) a model can use while still loading fully on the GPU.
This is test 1 in [`../README.md`](../README.md).

## Usage

```bash
python3 gpu_fit.py MODEL LOW_FITS HIGH [STEP]
# e.g. python3 gpu_fit.py gemma4:e4b 8192 131072
```

- `LOW_FITS` is a context you know fits; `HIGH` is one that may not. `STEP` defaults to 1024.
- Each try unloads every model, loads `MODEL` with only `num_ctx` set, and reads `/api/ps`. A binary search
  narrows it down to the largest size that reports full GPU use.

## Check the result in the logs

`ollama ps` and `/api/ps` can report less than 100% on the GPU even when every layer is there, because the
token-embedding table always stays in system RAM. Confirm with:

```bash
journalctl -u ollama --since "-2 min" --no-pager | grep -E "offloaded|model buffer size"
```

Fully on GPU means `offloaded N/N layers`, and the only `CPU_Mapped model buffer` is the fixed embedding one.
Run it a couple of times near the limit: free GPU memory changes from moment to moment.

## Needs

Ollama at `http://localhost:11434` and `python3` (standard library only). Unloads any loaded models while it runs.
