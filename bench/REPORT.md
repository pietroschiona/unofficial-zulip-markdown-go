# Benchmark report — Zulip tabbed sections

Date: 2026-11-23. Machine: Linux 7.0.0-43-generic, x86_64, Python 3.14.4 on the host,
upstream side in the pinned image `zulip-md-py:1`.

## What is compared

Both sides run the same six-document corpus (`testdata/corpus`) 200 times per run.
Each side times only its own in-process loop and prints `loop_ns` as JSON:
Python times `TabbedSectionsPreprocessor.run` over the parsed documents, Go times
`markdown.Run` over the same split lines. Container start-up, process start-up and
file reading are outside the measured window on both sides.

`checksum` in both outputs is the byte length of the concatenated rendered output
(874600), so the two sides are compared on identical work.

## Result

| metric | source (Python) | target (Go) | ratio |
|---|---|---|---|
| median loop, 6 docs × 200 reps | 49.12 ms | 10.07 ms | **4.88×** |
| p95 | 51.24 ms | 11.24 ms | 4.56× |

The comparison floor is 2.0×; the run passed with 4.88×. Evidence:
`bench/evidence/results.json` (recorded run) and `bench/results.json` (repo-local
`bench/run.sh`, 4.79×, same 5-run median scheme).

## Why the Go side is faster here

The upstream loop runs regexp work through Python's `re` module for every line of
every document, then assembles strings. The Go port pre-compiles the same three
patterns once and joins lines with `strings.Join` inside a `strings.Builder`-free
slice assembly; the remaining cost is the three anchored regexp matches per line.
Nothing was memoised and no corpus-specific shortcut was introduced — the same
code path renders arbitrary input.

## How to reproduce

```
./bench/run.sh          # builds the bench binary, runs source and target 5× interleaved
```

The oracle image is rebuilt with `docker build -t zulip-md-py:1 bench/py`; package
versions are pinned in `bench/py/requirements.txt`, so expected outputs are stable.

## Limits of the claim

This is a single-machine measurement of one module on one corpus. It says the Go
port removes a Python-interpreter cost per document; it does not claim the same
ratio on other hardware or other Zulip modules. The corpus is small and
synthetic-by-shape (six documents); it is a correctness fixture first and a
benchmark second.
