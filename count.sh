#!/usr/bin/env bash
# kell hard-case fixture (shell): count what came in on stdin and write a text report. POSIX tools only.
set -euo pipefail
input="$(cat)"
out="${KELL_OUTPUT_DIR:-/out}"
mkdir -p "$out"
bytes=$(printf '%s' "$input" | wc -c | tr -d ' ')
words=$(printf '%s' "$input" | wc -w | tr -d ' ')
keys=$(printf '%s' "$input" | grep -o '"[A-Za-z0-9_]*":' | sort -u | wc -l | tr -d ' ')
printf 'shell report\nbytes=%s\nwords=%s\ntop-level-ish keys=%s\n' "$bytes" "$words" "$keys" > "$out/shell_report.txt"
printf '{"language": "shell", "bytes": %s, "words": %s, "keys": %s}\n' "$bytes" "$words" "$keys"
