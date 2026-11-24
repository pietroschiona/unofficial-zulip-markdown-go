# Evidence

Every number below has one command and one artifact. The hash is the SHA-256
of the artifact, truncated to 16 hex characters; if the artifact changes
without the manifest being updated, `scripts/build-evidence.py --check` fails.

Host: Linux 7.0.0-43-generic x86_64, Go 1.25.1

| Claim | Command | Last run | Artifact | SHA-256 |
|---|---|---|---|---|
| about 4.9x | `./bench/run.sh` | 2026-11-24 | `bench/evidence/results.json` | `0de90c1905b62c3f` |
| 6/6 corpus cases identical | `./verify.sh` | 2026-11-24 | `testdata/SHA256SUMS` | `7003639d668c89b7` |

Reproduce from a clean clone; no cache, no absolute path.

