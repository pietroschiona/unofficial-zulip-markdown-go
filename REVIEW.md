# Review

## Automated review — 2026-11-24

Reviewer: **Codex CLI 0.172.0**, run as `codex exec --sandbox read-only`,
model `opencode-go/deepseek-v4.1-flash`. This is an **automated** reviewer, not
a human: no person has signed this repository, and nothing here should be read
as a human endorsement. The agent could read and run commands but not modify
the tree.

Command, for anyone re-running it: `scripts/independent-review.sh <repo> <out>`
in the private factory, or directly
`codex exec -s read-only -C . "<the review prompt>"`. Reproducing the *checks*
needs only `./verify.sh`.

Scope: the working tree at the commit named below — the port, corpus and gate,
the benchmark scripts and evidence, the documentation claims, and the CI
configuration.

Limits: the agent ran in a read-only sandbox without Docker socket permission
and without network, so it did not rebuild the image, did not re-run the oracle,
and did not re-run `bench/run.sh`; it worked from the prebuilt binary and the
recorded artifacts. It could not verify the pinned upstream commit. Those gaps
are open, not closed.

### What the reviewer found, and what was done

1. **High — a CRLF document passed through silently.** `port/cmd/zulipmd/main.go`
   split the input on `"\n"` only, so every line kept its `"\r"`, no marker
   regex matched, and a document that an LF file rejects exited 0. Upstream
   Python reads with universal newlines, so the port was wrong, not strict.
   **Fixed**: `markdown.Document` normalizes `\r\n` and lone `\r` to `\n`; the
   CLI and the bench both use it; `port/markdown/document_test.go` pins the
   LF-twin equality and the fail-closed unknown-key case; an end-to-end run of
   the CRLF twin now exits 2.
2. **Medium — CI never ran the oracle or the negative gate.** **Fixed for the
   negative gate**: the workflow runs `scripts/verify-negative.sh` after the
   gate. The oracle stays a manual path: it needs a network clone of the
   upstream checkout and proves provenance, not a regression on this tree
   (`VERIFY.md`).
3. **Medium — `EVIDENCE.md` promised an evidence checker that does not exist.**
   **Fixed**: the file now says the hash is recomputed by hand with
   `sha256sum`.
4. **Medium — the benchmark artifacts did not match their claims.** `run.sh`
   wrote medians only while the evidence carried p95; the README said "raw
   samples"; `REPORT.md` claimed a 2.0× floor the script did not check;
   `source.sh` did not check the image; `make bench` skipped the image.
   **Fixed**: `run.sh` records per-run samples, p95 and the floor, fails below
   the floor, and fails loudly when the image is missing; `Makefile` builds the
   image for `bench`; the README wording matches what the files contain.
5. **Medium — three claimed deliverables were untracked.** **Fixed**:
   `.github/workflows/bench-smoke.yml`, `LEGAL.md` and `bench/HOST.md` are
   tracked.
6. **Low — documentation did not match the commands.** The `--setup` side
   effects, the gate's expected last line (a following `elapsed_s:` line) and
   the missing `PATH` note. **Fixed** in `README.md` and `VERIFY.md`.
7. **Low — the negative test did not isolate the shell comparison layer.**
   Appending to an expected file made the Go test fail first, so the byte
   comparison in `verify.sh` was never exercised. **Fixed**: the script now
   swaps the built CLI for a wrapper that appends one byte and updates the
   recorded binary hash; corpus, expected bytes and checksums stay valid, so
   only the shell layer can fail — and it does.

## Checked

- Every corpus case is byte-compared, including the recorded exit codes.
- The oracle imports the vendored `tabbed_sections.py` and `priorities.py`
  unchanged; their SHA-256 values match the pinned commit
  (`bench/evidence/upstream-check.log`).
- The image is pinned by base digest and by wheel hashes, and `--setup` checks
  the installed versions by importing them.
- The port uses only the Go standard library.
- Expected outputs are never produced by the Go code (`UPSTREAM.md`).

## Known limits

- The corpus is a behaviour sample, not the upstream test suite.
- Error cases differ by design: upstream raises, the port exits 2 with a
  message; the corpus contains only valid documents (`UPSTREAM.md`).
- The benchmark number is local to one machine and one corpus, and the
  recorded run is the one in `bench/evidence/results.json`.
- No fuzzing or property-based testing was run.

## Re-check

`./verify.sh` and `./verify.sh --oracle --upstream DIR` are the commands a
reviewer runs first. If either fails, the claim in `PROOF.md` does not hold.
`./scripts/verify-negative.sh` proves the gate can fail.
