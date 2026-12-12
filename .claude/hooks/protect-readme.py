#!/usr/bin/env python3
"""PreToolUse hook: block any Edit/Write that changes the HUMAN-ONLY block of README.md."""
import json, os, re, sys

BLOCK = re.compile(r"<!-- HUMAN-ONLY:START.*?<!-- HUMAN-ONLY:END -->", re.S)

def block_of(text):
    m = BLOCK.search(text or "")
    return m.group(0) if m else None

data = json.load(sys.stdin)
tool, inp = data.get("tool_name"), data.get("tool_input", {})
path = inp.get("file_path", "")
if os.path.basename(path) != "README.md" or not os.path.isfile(path):
    sys.exit(0)
old = open(path, encoding="utf-8").read()
protected = block_of(old)
if protected is None:
    sys.exit(0)

if tool == "Write":
    new = inp.get("content", "")
elif tool == "Edit":
    o, n = inp.get("old_string", ""), inp.get("new_string", "")
    new = old.replace(o, n) if inp.get("replace_all") else old.replace(o, n, 1)
else:
    sys.exit(0)

if block_of(new) != protected:
    print("Blocked: this edit changes the hand-written HUMAN-ONLY section of README.md. "
          "AI must not edit that section; see CLAUDE.md.", file=sys.stderr)
    sys.exit(2)
