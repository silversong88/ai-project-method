#!/usr/bin/env bash
# Deploy the current commit on main to production. Settings come from project.conf.
#
# Gated: it refuses to run unless
#   - a person runs it from a terminal (not an AI), and types the commit id to approve,
#   - the working tree is clean and on main, so only committed code ships,
#   - scripts/test.sh passes.
# After the switch it health-checks the site and rolls back to the previous release on failure.
#
# Layout on the server (PROD_APP_DIR):
#   releases/<timestamp>-<sha>/   one folder per deploy (the 5 newest are kept)
#   current -> releases/...       the live release
# A release may provide scripts/remote/activate.sh (install, build, migrate) and
# scripts/remote/restart.sh (restart the app); both run on the server with APP_DIR set.
# A rollback switches the code back. It does not undo database migrations, so write
# migrations the previous release can still run against.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
. ./project.conf

SSH="${DEPLOY_SSH:-ssh}"
HEALTH_RETRIES="${DEPLOY_HEALTH_RETRIES:-10}"
KEEP_RELEASES=5

fail() { echo "deploy-prod: $*" >&2; exit 1; }
remote() { "$SSH" "$PROD_SSH" "$1"; }

# 1. A person, at a terminal
[ -z "${CLAUDECODE:-}" ] || fail "this must be run by a person in their own terminal, not by an AI."
[ -t 0 ] || fail "no terminal to approve from. Run this yourself in a terminal."

# 2. Production is set up in project.conf
for name in PROD_SSH PROD_APP_DIR PROD_HEALTH_URL; do
  [ -n "${!name:-}" ] || fail "$name is empty in project.conf. Set up production first."
done
case "$PROD_APP_DIR" in /*/*) ;; *) fail "PROD_APP_DIR must be a full path, like /srv/myapp." ;; esac

# 3. Only committed code from main
[ -z "$(git status --porcelain)" ] || fail "there are uncommitted changes. Commit or stash them first."
branch="$(git rev-parse --abbrev-ref HEAD)"
[ "$branch" = "main" ] || fail "you're on '$branch'. Production deploys only come from main."
sha="$(git rev-parse --short HEAD)"

# 4. Tests must pass
echo "Running tests..."
scripts/test.sh || fail "Tests failed. Nothing was deployed."

# 5. Show what's going out and ask for approval
live="$(remote "cat '$PROD_APP_DIR/current/REVISION' 2>/dev/null || true")"
echo
echo "Production now runs: ${live:-nothing yet}"
echo "About to deploy:     $sha ($(git log -1 --format=%s))"
if [ -n "$live" ] && git cat-file -e "$live^{commit}" 2>/dev/null; then
  echo "Changes:"
  git log --oneline "$live..HEAD" | sed 's/^/  /'
fi
echo
read -r -p "Type the commit id ($sha) to approve this production deploy: " typed
[ "$typed" = "$sha" ] || fail "Not approved. Nothing was deployed."

# 6. Upload the release (git archive: committed files only)
release="$(date -u +%Y%m%d%H%M%S%N)-$sha"
rdir="$PROD_APP_DIR/releases/$release"
echo "Uploading release $release..."
git archive --format=tar HEAD | remote "mkdir -p '$rdir' && tar -x -C '$rdir' && echo '$sha' > '$rdir/REVISION'"

run_release_hook() {  # run_release_hook <release dir> <activate|restart>
  remote "if [ -x '$1/scripts/remote/$2.sh' ]; then cd '$1' && APP_DIR='$PROD_APP_DIR' ./scripts/remote/$2.sh; else echo 'no $2 step in this release, skipping'; fi"
}

run_release_hook "$rdir" activate || fail "the activate step failed. The live release was not changed."

# 7. Switch, restart, health-check
previous="$(remote "readlink '$PROD_APP_DIR/current' 2>/dev/null || true")"
switch_to() { remote "ln -sfn '$1' '$PROD_APP_DIR/current.new' && mv -T '$PROD_APP_DIR/current.new' '$PROD_APP_DIR/current'"; }

switch_to "$rdir"
run_release_hook "$rdir" restart || true

healthy=false
for _ in $(seq "$HEALTH_RETRIES"); do
  if curl -fsS -o /dev/null "$PROD_HEALTH_URL"; then healthy=true; break; fi
  [ "$HEALTH_RETRIES" -gt 1 ] && sleep 3
done

mkdir -p logs
if ! $healthy; then
  if [ -n "$previous" ]; then
    switch_to "$previous"
    run_release_hook "$previous" restart || true
    echo "$(date -u +%FT%TZ) $sha FAILED health check, rolled back to $(basename "$previous")" >> logs/deployments.log
    fail "Health check failed at $PROD_HEALTH_URL. Rolled back to $(basename "$previous")."
  fi
  echo "$(date -u +%FT%TZ) $sha FAILED health check, nothing to roll back to" >> logs/deployments.log
  fail "Health check failed at $PROD_HEALTH_URL, and there is no earlier release to roll back to."
fi

# 8. Keep the newest releases (never the live one)
remote "cd '$PROD_APP_DIR/releases' && ls -1 | sort -r | tail -n +$((KEEP_RELEASES + 1)) | grep -vx '$release' | xargs -r rm -rf --"

echo "$(date -u +%FT%TZ) $sha deployed as $release" >> logs/deployments.log
echo "Deployed $sha to production."
