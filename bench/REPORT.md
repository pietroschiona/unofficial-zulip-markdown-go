# Benchmark report — Zulip tabbed sections

Date: 2026-11-24. Machine: Linux 7.0.0-43-generic, x86_64, Python 3.14.4 on the host,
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

Recorded run: 2 warmup runs per side, then 20 measured runs per side,
alternating order.

| metric | source (Python) | target (Go) | ratio |
|---|---|---|---|
| median loop, 6 docs × 200 reps | 48.14 ms | 9.88 ms | **4.87×** |
| p95 | 52.72 ms | 10.77 ms | 4.90× |

The comparison floor is 2.0×; the run passed with 4.87×. Evidence:
`bench/evidence/results.json` (recorded run). A local `./bench/run.sh` writes
its own run to `bench/results.json`. Other runs measured 4.88× and 4.93×,
so the claim is "about 4.9×", not a decimal to chase.

## Why the Go side is faster here

The upstream loop runs regexp work through Python's `re` module for every line of
every document, then assembles strings. The Go port pre-compiles the same three
patterns once and joins lines with `strings.Join` inside a `strings.Builder`-free
slice assembly; the remaining cost is the three anchored regexp matches per line.
Nothing was memoised and no corpus-specific shortcut was introduced — the same
code path renders arbitrary input.

## How to reproduce

```
./bench/run.sh          # builds the bench binary, runs source and target 20× interleaved
```

The oracle image is rebuilt with `docker build -t zulip-md-py:1 bench/py`; package
versions are pinned in `bench/py/requirements.txt`, so expected outputs are stable.

Canonical claim (source: `bench/PUBLIC.json`): **about 4.9×**.
