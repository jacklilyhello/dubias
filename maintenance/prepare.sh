#!/usr/bin/env bash
# The same trusted preparation step runs in the read-only and write jobs.
set -euo pipefail
base=$(cat maintenance/upstream.sha)
[[ "$SOURCE" =~ ^[A-Za-z0-9-]+/dubias$ ]]
[[ "$base" =~ ^[a-f0-9]{40}$ && "$TARGET" =~ ^[a-f0-9]{40}$ ]]
git fetch --no-tags --depth=1 "https://github.com/$SOURCE.git" "$base" "$TARGET"
tree=$(python3 -I maintenance/sync.py "$TARGET")
python3 -I maintenance/check_site.py
git diff --cached --check
git diff --cached --stat
[[ "$tree" =~ ^[a-f0-9]{40}$ ]]
echo "tree=$tree" >> "$GITHUB_OUTPUT"
