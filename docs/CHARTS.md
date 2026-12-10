# Charts

`docs/img/speedup.svg` and `docs/img/latency.svg` are generated, not drawn.

## Input and output

`scripts/charts.py` reads `bench/evidence/results.json`, checks it against
`bench/PUBLIC.json`, and writes both SVGs into `docs/img`. Every plotted value,
count and label comes from those files: no number is typed into the artwork.
The generator fails closed (exit 2) on missing or invalid evidence — no
fallback, no guessed value.

```sh
python3 scripts/charts.py           # regenerate docs/img/*.svg
python3 scripts/charts.py --check   # compare with the committed files
```

`--check` renders into a temporary directory and never writes into the repo.
It prints `charts: ok` on a byte-for-byte match; the first difference prints
`charts: FAIL docs/img/<name>.svg (run: python3 scripts/charts.py)` and exits 3.
CI runs it, so a chart that drifts from the evidence blocks the change.

## After a new measurement

Run `make charts`, review the diff, and commit the SVG together with the new
`bench/evidence/results.json` and `bench/PUBLIC.json`. A number in a chart is
only as good as the file behind it: change the evidence first, then regenerate.
`make verify` runs the chart check before `./verify.sh`.

## Why a fixed light surface

The SVG is white with dark text because GitHub's image preview does not follow
the reader's light/dark theme reliably. The palette is fixed in the generator:
blue for the Go port, orange for upstream, grey for the reference line and
axis, and no colour is the only carrier of meaning (bars also carry labels).

## What the chart does not prove

Both charts report one machine and one recorded measurement: a median of 20
runs after 2 warmup runs, with the in-process loop and startup excluded. They
are evidence about this corpus on this host, not a promise of speedup on your
workload, and not a claim about correctness. Correctness is checked separately
by `./verify.sh` (6/6 corpus cases).

## Unit tests

`make charts-test` runs `tests/test_charts.py`: fractional tick labels, the
fail-closed axis, and byte-identical output across two builds. CI runs it.
