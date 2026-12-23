#!/usr/bin/env bash
# Downloads the pinned Jami sources into $1 (default: build/) and applies Chatty's changes.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:-$root/build}"
source "$root/upstream.env"

fetch() { # repo commit dir
  git init -q "$3"
  git -C "$3" fetch -q --depth 1 "$1" "$2"
  git -C "$3" checkout -q FETCH_HEAD
}

fetch "$CLIENT_REPO" "$CLIENT_COMMIT" "$dest"
fetch "$DAEMON_REPO" "$DAEMON_COMMIT" "$dest/daemon"
python3 "$root/scripts/apply_changes.py" "$dest"
