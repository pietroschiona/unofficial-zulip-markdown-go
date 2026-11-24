#!/bin/sh
# Oracle for one corpus document: runs the vendored upstream Zulip
# TabbedSectionsPreprocessor in the locally built, pinned image.
# It never builds or pulls: run ./verify.sh --setup first.
set -eu
cd "$(dirname "$0")/.."
REPO=unofficial-zulip-markdown-go
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/$REPO"
IMAGE=zulip-md-py:1
arg="${1:?input}"
shift
case "$arg" in
  "$PWD"/*) arg="${arg#"$PWD"/}" ;;
esac
[ -f "$CACHE/image-id" ] \
  || { echo "oracle: no image recorded; run ./verify.sh --setup" >&2; exit 2; }
id=$(docker image inspect --format '{{.Id}}' "$IMAGE" 2>/dev/null) \
  || { echo "oracle: image $IMAGE missing; run ./verify.sh --setup" >&2; exit 2; }
[ "$id" = "$(cat "$CACHE/image-id")" ] \
  || { echo "oracle: image $IMAGE differs from setup; run ./verify.sh --setup" >&2; exit 2; }
exec docker run --pull=never --rm -v "$PWD:/work:ro" -w /work "$IMAGE" \
  python bench/py/oracle.py "$arg" "$@"
