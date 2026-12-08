#!/usr/bin/env python3
"""Compare local (Ollama) and cloud (Claude) usage by day.
Usage: python3 usage_report.py [days]   (default 14)

Local:  ~/.claude/local-ai-usage.jsonl, written by the log_local_usage.py hook. Token counts are
        estimates (4 characters per token): the Ollama MCP tool doesn't return real counts.
Cloud:  Claude Code's own transcripts, ~/.claude/projects/**/*.jsonl (subagents included).
        Real token counts from the API. "Fresh in" is uncached input plus cache writes;
        "cache read" is input re-read from the prompt cache, which is far cheaper.
        Transcripts are deleted after cleanupPeriodDays (default 30), so older days drop out.
"""
import glob, json, os, sys
from collections import defaultdict
from datetime import datetime, timedelta

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 14
since = (datetime.now() - timedelta(days=DAYS - 1)).strftime("%Y-%m-%d")
day = lambda ts: datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")

cloud = defaultdict(lambda: defaultdict(int))
cloud_models = defaultdict(int)
seen = set()
for path in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"), recursive=True):
    try:
        lines = open(path, errors="replace")
    except OSError:
        continue
    for line in lines:
        if '"usage"' not in line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        m = r.get("message") or {}
        u = m.get("usage")
        key = m.get("id") or r.get("requestId")
        if r.get("type") != "assistant" or not u or not r.get("timestamp") or key in seen:
            continue
        seen.add(key)
        d = day(r["timestamp"])
        if d < since:
            continue
        c = cloud[d]
        c["requests"] += 1
        c["fresh_in"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        c["cache_read"] += u.get("cache_read_input_tokens", 0)
        c["out"] += u.get("output_tokens", 0)
        cloud_models[m.get("model", "?")] += 1

local = defaultdict(lambda: defaultdict(int))
local_models = defaultdict(int)
log = os.path.expanduser("~/.claude/local-ai-usage.jsonl")
if os.path.exists(log):
    for line in open(log):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        d = day(r["time"])
        if d < since:
            continue
        l = local[d]
        l["calls"] += 1
        l["in"] += r.get("est_input_tokens", 0)
        l["out"] += r.get("est_output_tokens", 0)
        l["ms"] += r.get("duration_ms", 0)
        local_models[r.get("model") or "?"] += 1

k = lambda n: f"{n / 1000:,.1f}k" if n >= 1000 else str(n)
print(f"Usage for the last {DAYS} days (since {since})\n")
print("| Day | Cloud requests | Cloud fresh in | Cloud cache read | Cloud out | Local calls | Local in (est) | Local out (est) | Local share of output |")
print("|---|---|---|---|---|---|---|---|---|")
tot_c, tot_l = defaultdict(int), defaultdict(int)
for d in sorted(set(cloud) | set(local)):
    c, l = cloud[d], local[d]
    for x in c: tot_c[x] += c[x]
    for x in l: tot_l[x] += l[x]
    share = l["out"] / (l["out"] + c["out"]) if l["out"] + c["out"] else 0
    print(f"| {d} | {c['requests']} | {k(c['fresh_in'])} | {k(c['cache_read'])} | {k(c['out'])} "
          f"| {l['calls']} | {k(l['in'])} | {k(l['out'])} | {share:.0%} |")
share = tot_l["out"] / (tot_l["out"] + tot_c["out"]) if tot_l["out"] + tot_c["out"] else 0
print(f"| **Total** | {tot_c['requests']} | {k(tot_c['fresh_in'])} | {k(tot_c['cache_read'])} | {k(tot_c['out'])} "
      f"| {tot_l['calls']} | {k(tot_l['in'])} | {k(tot_l['out'])} | {share:.0%} |")
print("\nCloud requests by model: " + (", ".join(f"{m} {n}" for m, n in sorted(cloud_models.items(), key=lambda x: -x[1])) or "none"))
print("Local calls by model:    " + (", ".join(f"{m} {n}" for m, n in sorted(local_models.items(), key=lambda x: -x[1])) or "none yet"))
if tot_l["ms"]:
    print(f"Local time spent:        {tot_l['ms'] / 60000:.1f} min")
