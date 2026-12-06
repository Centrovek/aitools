#!/usr/bin/env python3
"""Binary-search the largest num_ctx at which a model loads 100% on GPU.
Usage: gpu_fit.py MODEL LOW_FITS HIGH [STEP]"""
import json, sys, time, urllib.request

HOST = "http://localhost:11434"

def call(path, body=None):
    req = urllib.request.Request(HOST + path, json.dumps(body).encode() if body else None,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)

def unload_all():
    for m in call("/api/ps")["models"]:
        call("/api/generate", {"model": m["name"], "keep_alive": 0})
    for _ in range(30):
        if not call("/api/ps")["models"]:
            return
        time.sleep(1)

def probe(model, ctx):
    unload_all()
    call("/api/generate", {"model": model, "keep_alive": "5m", "options": {"num_ctx": ctx}})
    m = next(m for m in call("/api/ps")["models"] if m["name"] == model)
    pct = 100 * m["size_vram"] / m["size"]
    print(f"{model} ctx={ctx} loaded={m.get('context_length')} "
          f"size={m['size']/2**30:.2f}GiB vram={m['size_vram']/2**30:.2f}GiB gpu={pct:.1f}%", flush=True)
    return m["size_vram"] >= m["size"]

model, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
step = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
if probe(model, hi):
    print(f"RESULT {model}: fits at the upper bound {hi}")
    sys.exit()
assert probe(model, lo), "lower bound does not fit"
while hi - lo > step:
    mid = (lo + hi) // 2 // step * step
    if mid <= lo:
        mid = lo + step
    if probe(model, mid):
        lo = mid
    else:
        hi = mid
print(f"RESULT {model}: largest full-GPU num_ctx = {lo} (spills at {hi})")
unload_all()
