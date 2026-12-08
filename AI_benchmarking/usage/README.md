# usage

Tracks how much Claude Code uses local Ollama models, so it can be compared with cloud (Claude) usage.

## Install

```bash
./install-usage-hook.sh              # install, or update
./install-usage-hook.sh --uninstall  # remove (the log is kept)
```

This copies the hook to `~/.claude/hooks/log_local_usage.py` and adds it to `~/.claude/settings.json` as a
PostToolUse hook on `ollama_chat` and `ollama_generate`. Your settings are saved to `settings.json.bak` first,
and any earlier entry for this hook is replaced, so running it again doesn't add a second one. It takes effect
in Claude Code sessions started afterwards.

## What gets logged

Each local model call adds a line to `~/.claude/local-ai-usage.jsonl`: time, session, folder, model,
characters in and out, estimated tokens and duration. Ollama's tool returns only the reply text, not token
counts, so tokens are estimated at 4 characters per token. If the hook fails, the call still goes through.

## Report

```bash
python3 usage_report.py [days]       # default 14
```

A table by day of cloud usage next to local usage. Cloud figures are real token counts read from Claude Code's
own session files (`~/.claude/projects/`, subagents included). "Fresh in" is new input; "cache read" is input
re-read from the prompt cache, which costs much less. Claude Code deletes session files after 30 days by default
(`cleanupPeriodDays`), so cloud history only goes back that far.

## Files

| File | What it is |
|---|---|
| `log_local_usage.py` | The hook. Reads the hook's JSON on stdin and appends one line to the log. |
| `usage_report.py` | The report. |
| `install-usage-hook.sh` | The installer. |
