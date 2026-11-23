# unofficial-zulip-markdown-go

An independent Go port of Zulip's tabbed-sections Markdown preprocessor
(`zerver/lib/markdown/tabbed_sections.py`). The port reproduces the exact HTML
upstream emits for `{start_tabs} … {end_tabs}` blocks, minus the Django layer, so
the behaviour can be reused outside Zulip.

- Upstream: `zulip/zulip` @ `3ed5a54415180957a108e987d3c59c7bed15147d`, Apache-2.0.
- Port: Apache-2.0, see `LICENSE` and `NOTICE`.
- What was ported, what was left out: `UPSTREAM.md`.
- Trademark policy: `TRADEMARKS.md`.

## Layout

```
port/            Go implementation, no third-party dependencies
  markdown/      tabs.go — the preprocessor
  cmd/zulipmd/   CLI: file argument or stdin → rendered Markdown on stdout
  cmd/bench/     in-process loop benchmark used for the speed comparison
bench/py/        upstream Python module (vendored verbatim) + oracle + bench
testdata/        frozen corpus (*.md) and upstream-generated expectations (*.out)
```

## Verify

```
cd port && go test ./...          # corpus: port output == upstream output
go build -trimpath -o bin/zulipmd ./cmd/zulipmd
./bin/zulipmd ../../testdata/corpus/01-basic.md
```

The expectations in `testdata/expected/` are produced by running the vendored
upstream module through python-markdown, never by the Go code. `bench/py/Dockerfile`
pins the interpreter and package versions, so the oracle is reproducible.

## Benchmark

```
./bench/run.sh
```

Runs the upstream preprocessor inside a pinned Docker image and the Go port on the
same host, five interleaved runs after one warm-up. Both sides report their own
in-process loop time (`loop_ns`), so interpreter and container start-up are
excluded. The measured ratio for this machine is recorded in `bench/REPORT.md`;
the factory-generated evidence lives in `bench/evidence/results.json`.

The number is a local measurement, not a promise: the two implementations differ
in their host runtime, and a different corpus will produce a different ratio.

## License

The ported behaviour follows Apache-2.0, as does the project as a whole. Upstream
files below `bench/py/upstream/` are byte-identical copies and keep their original
copyright; see `NOTICE`.
