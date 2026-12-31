#!/usr/bin/env bash
# Copy the template into a project folder: ./start-project.sh <folder>
# Never overwrites. A file that's already there is left alone and listed.
set -euo pipefail
[ $# -eq 1 ] || { echo "Usage: ./start-project.sh <project folder>" >&2; exit 2; }
template="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/template"
mkdir -p "$1"
target="$(cd "$1" && pwd)"

kept=()
while IFS= read -r -d '' file; do
  rel="${file#"$template"/}"
  case "$rel" in
    *__pycache__*) continue ;;
    CLAUDE.template.md) dest="CLAUDE.md" ;;
    gitignore.template) dest=".gitignore" ;;
    *) dest="$rel" ;;
  esac
  if [ -e "$target/$dest" ]; then kept+=("$dest"); continue; fi
  mkdir -p "$(dirname "$target/$dest")"
  cp -p "$file" "$target/$dest"
done < <(find "$template" -type f -print0)

[ -e "$target/.git" ] || git init -q -b main "$target"

echo "Template copied to $target"
if [ "${#kept[@]}" -gt 0 ]; then
  echo "Already there, so left alone. Merge these by hand:"
  printf '  %s\n' "${kept[@]}"
fi
echo "Next: fill in the {{…}} parts of CLAUDE.md, set APP_NAME in project.conf, then run scripts/test.sh."
