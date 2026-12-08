#!/usr/bin/env bash
# Queued 2026-12-05: test gemma4:12b-it-qat at Ollama's default context (4096 on this GPU),
# after the running language test finishes. Runs from AI_benchmarking/ wherever it's started.
set -u
cd "$(dirname "$0")/.."
while pgrep -f "langtest.py 3 gpt-oss" >/dev/null; do sleep 30; done
echo "== $(date '+%F %T') current language test finished; starting gemma4:12b-it-qat at default context"
python3 -I context_test/context_test_builtin.py gemma4:12b-it-qat | tee context_test/context_test_12b_default.out
python3 langtest/langtest.py 3 gemma4:12b-it-qat 2>&1 | tee -a langtest/run.log
echo "== $(date '+%F %T') queue finished"
