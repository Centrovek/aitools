#!/usr/bin/env python3
"""PostToolUse hook: log each local Ollama call Claude Code makes, for comparison with cloud usage.
Reads the hook's JSON on stdin and appends one line to ~/.claude/local-ai-usage.jsonl.
The ollama-mcp server returns only the reply text, not token counts, so tokens are estimated
at 4 characters per token. Never fails the tool call: any error is ignored."""
import json, os, sys, time

LOG = os.path.expanduser("~/.claude/local-ai-usage.jsonl")


def text_of(x):
    """All the text in a value, whatever its shape (string, MCP content list, dict)."""
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "".join(text_of(i) for i in x)
    if isinstance(x, dict):
        if "text" in x:
            return text_of(x["text"])
        if "content" in x:
            return text_of(x["content"])
        return json.dumps(x)
    return ""


try:
    h = json.load(sys.stdin)
    inp = h.get("tool_input") or {}
    if isinstance(inp.get("messages"), list):
        prompt = "".join(text_of(m.get("content", "")) for m in inp["messages"] if isinstance(m, dict))
    else:
        prompt = text_of(inp.get("prompt", ""))
    reply = text_of(h.get("tool_response", ""))
    row = {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "session": h.get("session_id"),
        "cwd": h.get("cwd"),
        "tool": h.get("tool_name"),
        "model": inp.get("model"),
        "prompt_chars": len(prompt),
        "reply_chars": len(reply),
        "est_input_tokens": round(len(prompt) / 4),
        "est_output_tokens": round(len(reply) / 4),
    }
    if "duration_ms" in h:
        row["duration_ms"] = h["duration_ms"]
    with open(LOG, "a") as f:
        f.write(json.dumps(row) + "\n")
except Exception:
    pass
