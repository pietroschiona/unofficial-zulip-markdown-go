#!/usr/bin/env python3
"""Corpus oracle for unofficial-zulip-markdown-go.

Runs the vendored, byte-identical Zulip TabbedSectionsPreprocessor on one
Markdown document and writes the preprocessor output to stdout. The expected
files under testdata/expected were produced with this script before the Go
port was written.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "upstream"))

import markdown  # noqa: E402
from zerver.lib.markdown.tabbed_sections import TabbedSectionsPreprocessor  # noqa: E402


def expand(text: str) -> str:
    preprocessor = TabbedSectionsPreprocessor(markdown.Markdown(), {})
    return "\n".join(preprocessor.run(text.split("\n")))


def main() -> int:
    if len(sys.argv) > 2:
        print("usage: oracle.py [document.md]", file=sys.stderr)
        return 2
    if len(sys.argv) == 2:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    sys.stdout.write(expand(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
