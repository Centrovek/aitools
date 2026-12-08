#!/usr/bin/env bash
# Download the benchmarked Ollama models and add the versions with full-GPU context sizes.
# Usage: models/setup_models.sh [--dry-run] [model ...]
#   With no model names, sets up every model below. Name models to set up only those,
#   by base name or context name, e.g.: models/setup_models.sh gpt-oss:20b-8k gemma4:26b-a4b-iq3s-30k
# Models already present are skipped, so it is safe to run again after an interruption.
# Context sizes come from modelfiles/*.Modelfile; see ../README.md, "Test 1", for how they were found.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY=0
[[ "${1:-}" == "--dry-run" ]] && { DRY=1; shift; }

# context model | Modelfile | download size (GB, approximate)
MODELS=(
  "gemma4:26b-a4b-iq3s-30k|gemma4-26b-a4b-iq3s-30k.Modelfile|12"
  "gpt-oss:20b-8k|gpt-oss-20b-8k.Modelfile|13"
  "gemma4:12b-it-qat-256k|gemma4-12b-it-qat-256k.Modelfile|7.2"
  "gemma4:e4b-128k|gemma4-e4b-128k.Modelfile|6.6"
)

have() { ollama show "$1" >/dev/null 2>&1; }
run() { echo "+ $*"; [[ $DRY == 1 ]] || "$@"; }

command -v ollama >/dev/null || { echo "ollama is not installed or not on PATH" >&2; exit 1; }
ollama list >/dev/null 2>&1 || { echo "Ollama isn't answering; start it with: sudo systemctl start ollama" >&2; exit 1; }

selected=0; failed=()
for entry in "${MODELS[@]}"; do
  IFS='|' read -r name file size <<<"$entry"
  modelfile="$HERE/modelfiles/$file"
  base="$(awk '/^FROM /{print $2; exit}' "$modelfile")"
  if (( $# )); then
    match=0
    for want in "$@"; do [[ "$want" == "$name" || "$want" == "$base" ]] && match=1; done
    (( match )) || continue
  fi
  selected=$((selected + 1))
  echo "== $name (from $base, about $size GB)"

  if have "$base"; then
    echo "   $base is already downloaded"
  elif ! run ollama pull "$base"; then
    echo "   download of $base failed" >&2; failed+=("$name"); continue
  fi

  if have "$name"; then
    echo "   $name already exists"
  elif ! run ollama create "$name" -f "$modelfile"; then
    echo "   creating $name failed" >&2; failed+=("$name"); continue
  fi
done

(( selected )) || { echo "No model matched: $*" >&2; exit 1; }
echo
[[ $DRY == 1 ]] && echo "Dry run: nothing was downloaded or created."
[[ $DRY == 1 ]] || ollama list
if (( ${#failed[@]} )); then echo "Failed: ${failed[*]}" >&2; exit 1; fi
