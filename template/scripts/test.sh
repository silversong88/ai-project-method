#!/usr/bin/env bash
# Run every stage in scripts/test-stages.txt side by side. This is the whole suite and the
# deploy gate: it always runs everything. It prints each stage's time, and the output of
# failing stages only.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

stages_file="${TEST_STAGES_FILE:-scripts/test-stages.txt}"
stages=()
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in ''|'#'*) continue ;; esac
  stages+=("$line")
done <"$stages_file"
[ "${#stages[@]}" -gt 0 ] || { echo "No stages in $stages_file, so nothing was tested." >&2; exit 1; }

out_dir=$(mktemp -d)
trap 'rm -rf "$out_dir"' EXIT

names=()
pids=()
for stage in "${stages[@]}"; do
  name=${stage%%|*}
  command=${stage#*|}
  (
    start=$SECONDS
    if bash -c "$command" >"$out_dir/$name.log" 2>&1; then status=0; else status=$?; fi
    echo "$status $((SECONDS - start))" >"$out_dir/$name.result"
  ) &
  names+=("$name")
  pids+=($!)
done

failed=0
for i in "${!names[@]}"; do
  wait "${pids[$i]}"
  name=${names[$i]}
  read -r status seconds <"$out_dir/$name.result"
  if [ "$status" -eq 0 ]; then
    echo "✓ $name (${seconds}s)"
  else
    failed=$((failed + 1))
    echo "✗ $name (${seconds}s), exit $status:"
    sed 's/^/    /' "$out_dir/$name.log"
  fi
done

total=${#names[@]}
if [ "$failed" -eq 0 ]; then
  echo "All $total stages passed."
else
  echo "$failed of $total stages failed."
  exit 1
fi
