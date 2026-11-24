# Review

## Status

Self-review by the author. No independent reviewer has signed this repository.
What follows is what was checked, not an endorsement by a third party.

## Checked

- Every branch of the preprocessor that the corpus reaches is exercised by at
  least one document, and every document is byte-compared.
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
- The benchmark number is local to one machine and one corpus.
- No fuzzing or property-based testing was run.

## Re-check

`./verify.sh` and `./verify.sh --oracle --upstream DIR` are the commands a
reviewer runs first. If either fails, the claim in `PROOF.md` does not hold.
