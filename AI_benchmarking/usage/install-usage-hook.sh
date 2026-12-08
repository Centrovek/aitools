#!/usr/bin/env bash
# install-usage-hook.sh — make Claude Code log every call it makes to a local Ollama model
#
# Usage:
#   ./install-usage-hook.sh             install, or update to the hook in this folder
#   ./install-usage-hook.sh --uninstall remove it (the log is kept)
#
# Installs:
#   ~/.claude/hooks/log_local_usage.py   the hook
#   ~/.claude/settings.json              a PostToolUse hook on ollama_chat and ollama_generate
#                                        (the old file is saved as settings.json.bak first)
# The log is ~/.claude/local-ai-usage.jsonl. Compare it with cloud usage: python3 usage_report.py [days]
# Takes effect in Claude Code sessions started after installing.

set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
HOOK_DIR="$HOME/.claude/hooks"
HOOK="$HOOK_DIR/log_local_usage.py"
SETTINGS="$HOME/.claude/settings.json"

info() { echo "==> $*"; }
die()  { echo "error: $*" >&2; exit 1; }

command -v python3 >/dev/null || die "python3 is needed"
mode=install
[[ "${1:-}" == "--uninstall" ]] && mode=uninstall
if [[ $mode == install ]]; then
    [[ -f "$HERE/log_local_usage.py" ]] || die "missing $HERE/log_local_usage.py"
    mkdir -p "$HOOK_DIR"
    install -m 755 "$HERE/log_local_usage.py" "$HOOK"
fi
mkdir -p "$(dirname "$SETTINGS")"
[[ -f "$SETTINGS" ]] && cp -p "$SETTINGS" "$SETTINGS.bak"

# Edit settings.json: drop any earlier entry for this hook, then add the current one (install only)
python3 - "$SETTINGS" "$HOOK" "$mode" <<'EOF'
import json, os, sys
path, hook, mode = sys.argv[1:]
try:
    with open(path) as f:
        s = json.load(f)
except FileNotFoundError:
    s = {}
except ValueError:
    sys.exit(f"error: {path} isn't valid JSON; fix it first (nothing was changed)")
post = s.setdefault("hooks", {}).setdefault("PostToolUse", [])
kept = []
for entry in post:
    entry["hooks"] = [h for h in entry.get("hooks", []) if "log_local_usage.py" not in h.get("command", "")]
    if entry["hooks"]:
        kept.append(entry)
if mode == "install":
    kept.append({"matcher": "mcp__ollama__ollama_chat|mcp__ollama__ollama_generate",
                 "hooks": [{"type": "command", "command": f"python3 {hook}", "timeout": 10}]})
s["hooks"]["PostToolUse"] = kept
if not kept:
    del s["hooks"]["PostToolUse"]
if not s["hooks"]:
    del s["hooks"]
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(s, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
EOF

if [[ $mode == uninstall ]]; then
    rm -f -- "$HOOK"
    rmdir -- "$HOOK_DIR" 2>/dev/null || true
    info "Usage hook removed. The log is kept at ~/.claude/local-ai-usage.jsonl"
else
    info "Installed: local model calls are logged to ~/.claude/local-ai-usage.jsonl"
    info "Starts in Claude Code sessions opened from now on. Report: python3 $HERE/usage_report.py [days]"
fi
