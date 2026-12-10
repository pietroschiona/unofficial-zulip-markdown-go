# unofficial-zulip-markdown-go

![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)
![Go 1.25](https://img.shields.io/badge/Go-1.25-00ADD8)
![verified 6/6](https://img.shields.io/badge/verified-6%2F6-brightgreen)
[![CI](https://github.com/pietroschiona/unofficial-zulip-markdown-go/actions/workflows/ci.yml/badge.svg)](https://github.com/pietroschiona/unofficial-zulip-markdown-go/actions/workflows/ci.yml)

An independent Go port of Zulip's tabbed-sections Markdown preprocessor
(`zerver/lib/markdown/tabbed_sections.py`), upstream `zulip/zulip` @ `3ed5a54`,
Apache-2.0.

This repository is Apache-2.0; see [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Not affiliated

This is an unofficial project. It is not affiliated with, endorsed by, or
sponsored by Zulip or Kandra Labs. Zulip is a trademark of its owner; see
[TRADEMARKS.md](TRADEMARKS.md). Vendored upstream files keep their copyright.

## Proof at a glance

| Corpus cases | Median | Floor | Claim | Date | Host |
| --- | --- | --- | --- | --- | --- |
| 6/6 | 4.87× (20 runs) | 2.0× | about 4.9x | 2026-11-24 | Linux 7.0.0-43-generic x86_64, Go 1.25.1 |

Corpus cases: `./verify.sh`. Median, claim, date and host: `bench/PUBLIC.json`.
Floor: `bench/evidence/results.json`.

## How verification works

```mermaid
flowchart LR
  A[input case] --> B[Go port]
  A --> C[upstream at pinned commit]
  B --> D[port output]
  C --> E[expected output]
  D --> F{byte compare}
  E --> F
  F -->|equal| G[PASS]
  F -->|different| H[FAIL]
```

Both sides receive the same input. The expected bytes were recorded by running
the upstream Python module under python-markdown in the pinned image; the
vendored files are hash-checked against the pinned commit and a reader can
re-derive the bytes with `./verify.sh --oracle`. The comparison is byte for
byte; the exit code is compared too when a case records one in
`testdata/expected/<case>.code` (no case here does: all six are valid documents
and exit 0).

## Verify in five minutes

Go 1.25 or newer and Docker for the oracle. The first command builds the port,
builds the pinned interpreter image from `bench/py/Dockerfile` and records its
ID. It needs network access; the other commands do not.

```sh
export PATH="$HOME/.local/go/bin:$PATH"
./verify.sh --setup
./verify.sh
# OK unofficial-zulip-markdown-go: 6/6
```

Reproduce the expected bytes from the upstream source:

```sh
git clone https://github.com/zulip/zulip upstream-checkout
git -C upstream-checkout checkout 3ed5a54415180957a108e987d3c59c7bed15147d
./verify.sh --oracle --upstream upstream-checkout
# OK unofficial-zulip-markdown-go: 6/6 (oracle)
```

The oracle bind-mounts `upstream-checkout`, so keep it on a path Docker shares:
Docker Desktop shares your home directory but not `/tmp`.

Neither command changes a tracked file. `--setup` builds `port/bin/zulipmd` and
`port/bin/bench` (gitignored), builds the pinned Python image, and writes the
toolchain state to `${XDG_CACHE_HOME:-$HOME/.cache}/unofficial-zulip-markdown-go`.
The no-flag run compiles and runs the Go tests, so it needs a Go toolchain too.
`testdata/SHA256SUMS` records every input, expected output and vendored file.

## Use it

```go
import "github.com/pietroschiona/unofficial-zulip-markdown-go/port/markdown"
```

```go
out, err := markdown.Run(strings.Split(source, "\n"))
```

Build the CLI, which reads a file or stdin and writes rendered Markdown:

```sh
cd port && go build -trimpath -o bin/zulipmd ./cmd/zulipmd
./bin/zulipmd ../testdata/corpus/01-basic.md
```

Invalid tab blocks return an error; the CLI exits 2 and writes to stderr.
There is no silent fallback.

## Performance

The benchmark runs the upstream preprocessor inside the pinned image and the
Go port on the same host, both reporting their own in-process loop time
(`loop_ns`) so interpreter and container startup are excluded. On the
development machine the recorded 20-run median is **4.87×**; repeated runs have
landed between **4.8× and 5.0×**. Treat the claim as **about 4.9×**.
Measured 2026-11-24. The method and per-case numbers are in
[bench/REPORT.md](bench/REPORT.md); the recorded medians, p95 and the 2.0×
floor are in `bench/evidence/results.json`, and a fresh `./bench/run.sh`
writes the per-run samples to `bench/results.json`.

![Measured speedup over upstream](docs/img/speedup.svg)
*Speedup per case against the acceptance floor; regenerated from `bench/evidence/results.json`. One machine, one measurement, not a promise.*

![Latency per case: upstream vs Go port](docs/img/latency.svg)
*Median latency of upstream and the Go port per case; same source and caveat: in-process work only, one machine, one measurement.*

## Limits

- Only `tabbed_sections.py` is ported. The rest of Zulip's Markdown pipeline
  (Django, extensions, renderers) is out of scope.
- The corpus is a behaviour sample of six inputs, not the upstream test suite.
- The host Python and Go runtimes differ; only preprocessor work is compared.
- This is a demonstration, not a drop-in replacement for Zulip Markdown.

## Docs map

- [PROOF.md](PROOF.md) — every claim and the command that checks it.
- [UPSTREAM.md](UPSTREAM.md) — commit, files, what was ported and what was not.
- [REVIEW.md](REVIEW.md) — what was checked, by the author, and known limits.
- [bench/REPORT.md](bench/REPORT.md) — method, per-case numbers, caveats.
- [docs/CHARTS.md](docs/CHARTS.md) — how the SVGs are generated and checked.
- [scripts/charts.py](scripts/charts.py) — the generator and its drift check.
- [HISTORY.md](HISTORY.md) — dated record of verification runs.
- [LICENSE](LICENSE), [NOTICE](NOTICE), [TRADEMARKS.md](TRADEMARKS.md).
