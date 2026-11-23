#!/usr/bin/env python3
"""Benchmark for the upstream Zulip tabbed-sections preprocessor.

Loads the document corpus once, then runs the preprocessor on every document
$repeat times, measuring only the loop with perf_counter_ns(). Startup cost is
excluded by the caller so the comparison stays honest.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "upstream"))

import markdown  # noqa: E402
from zerver.lib.markdown.tabbed_sections import TabbedSectionsPreprocessor  # noqa: E402


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: bench.py <corpus-dir|document.md> <repeat>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    repeat = int(sys.argv[2])
    if repeat < 1:
        print("repeat must be a positive integer", file=sys.stderr)
        return 2

    if path.is_dir():
        files = sorted(path.glob("*.md"))
        if not files:
            print(f"no corpus files in {path}", file=sys.stderr)
            return 2
    else:
        files = [path]

    docs = [p.read_text(encoding="utf-8").split("\n") for p in files]
    if not docs:
        print("empty corpus", file=sys.stderr)
        return 2

    preprocessor = TabbedSectionsPreprocessor(markdown.Markdown(), {})
    checksum = 0
    start = time.perf_counter_ns()
    for _ in range(repeat):
        for doc in docs:
            checksum += len("\n".join(preprocessor.run(doc)))
    elapsed = time.perf_counter_ns() - start

    print(json.dumps({
        "impl": "py-zulip-tabbed-sections",
        "requests": len(docs),
        "repeat": repeat,
        "loop_ns": elapsed,
        "checksum": checksum,
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
