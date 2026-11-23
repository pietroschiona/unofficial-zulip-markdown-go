#!/bin/sh
# Upstream Python baseline for the bench. Requires the image built from
# bench/py/Dockerfile (pinned markdown and typing-extensions); the repository
# is mounted read-only and nothing is written inside it.
set -eu
cd "$(dirname "$0")/.."
arg="${1:?input}"
[ $# -eq 0 ] || shift
case "$arg" in
  "$PWD"/*) arg="${arg#"$PWD"/}" ;;
esac
exec docker run --rm -v "$PWD:/work:ro" -w /work zulip-md-py:1 \
  python bench/py/bench.py "$arg" "$@"
