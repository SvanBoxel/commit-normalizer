#!/bin/sh
# Install the commit-msg hook into the current git repository.
set -e

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
if [ -z "$REPO_ROOT" ]; then
    echo "Error: not inside a git repository." >&2
    exit 1
fi

HOOKS_DIR="$REPO_ROOT/.git/hooks"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Copy the hook
cp "$SCRIPT_DIR/commit-msg" "$HOOKS_DIR/commit-msg"
chmod +x "$HOOKS_DIR/commit-msg"

# Copy the normalizer next to the hook so it can be found
cp "$SCRIPT_DIR/normalize_commit.py" "$HOOKS_DIR/normalize_commit.py"

echo "Installed commit-msg hook to $HOOKS_DIR/commit-msg"
echo "Run 'git commit' as usual — messages will be normalized automatically."
