# Evidence and verification

This record covers the benchmark design commit
[`8e981a3`](https://github.com/zachshallbetter/isobar/commit/8e981a3672381f152250532e69adef50c9ab20f7)
and its base [`487dd97`](https://github.com/zachshallbetter/isobar/commit/487dd9795052c5e87ca62db5878be7b1480cc41e).
See the [implementation review](review.md) for the draft tickets and the mapping
from issues #1–6 to merged pull requests.

## Verified on the review branch

| Check | Result |
| --- | --- |
| Clean checkout, offline corpus generation | All 108 fixtures generated, totaling 40,255,488 bytes |
| Independent read of materialized files | Filenames, sizes, and SHA-256 digests matched the lock |
| Corpus lock changed in a temporary checkout | Verification failed before creating the output directory |
| Output directory already exists | Materialization failed with all existing fixture files intact |
| Existing blocked timing tests | 9 passed |
| Existing whole-artifact tests | 10 passed against the workspace's system libdeflate and libzstd |
| Full conformance | Incomplete in this workspace. Ruby and pinned report inputs were unavailable. The initial discovery run also lacked explicit native library paths. |
| Pinned codec builds and two-host measurement | Pending. The codec source lock and build recipe are available for reproduction. |

The artifact test result establishes compatibility with the workspace libraries.
The [implementation lock](implementations.lock) identifies the commits intended
for the benchmark. Native binary digests are captured per host after building.
For the full test prerequisites and the Python and Ruby replay setup, see
[conformance](../../conformance/README.md#run-the-complete-local-suite).

From a clean checkout, run the verify-only command, then materialize into
a fresh directory and run the existing timing tests.

```sh
python3 -B benchmarks/reproducible-v1/materialize.py
corpus_check=$(mktemp -d)
python3 -B benchmarks/reproducible-v1/materialize.py "$corpus_check/fixtures"
python3 -B -m unittest -v research.experiments.test_blocked_timing
```

The materializer verifies all generated content before it begins writing.
An I/O interruption during the write can leave an incomplete output directory.
Use a fresh directory on retry and verify the materialized file contents before
using them for capture.

## Prior evidence and its limits

| Source | What it establishes | Limit |
| --- | --- | --- |
| [Blocked timing pilot](../../research/measurement-methodology.md#executed-blocked-timing-pilot) | Counterbalanced gzip 1/6 encode batches and worker-level variation on macOS ARM64 and a Linux ARM64 guest | One 64 KiB fixture, different builds, and a guest on the same physical host. The Linux x86-64 suite target is still outstanding. |
| [Whole-artifact conformance](../../conformance/README.md#verify-whole-gzip-and-zstandard-artifacts) | Candidate and reference paths check complete artifacts, boundaries, trailing failures, and exact output | Fixture conformance and bounded decoding; the reference Zstandard path shares libzstd with the candidate. |
| [Cross-codec encode pilot](../../research/experiments/README.md#run-the-gzip-and-zstandard-encode-pilot) | Fresh encode intervals, separate validation, saved plan, artifact hashes, and independent ratio-inclusive replay for gzip-6 and zstd-3 | Single input, encode timing only. The reproduction command generates a fresh run; its timing depends on the host and builds. |
| [Aggregate report imports](../../research/measurement-evidence.md#aggregate-report-imports) | Pinned lzbench and TurboBench report rows can preserve aggregate metrics and producer/report provenance | Aggregates do not qualify as raw trials or supply missing uncertainty and comparison conditions. |

## Proposed suite bundle and replay obligations

Use the [IBS-0003 evidence model](../../specifications/IBS-0003.md) for
observations and validation, and retain the [IBS-0004 replay rules](../../specifications/IBS-0004.md)
where applicable. The following describes what the suite must preserve.
The serialization, sharding, identifiers, and compatibility version require
review before implementation.

| Recorded data | Required binding or check |
| --- | --- |
| Suite, corpus, implementation locks, and schedule | Save before capture. Preserve the Isobar revision, plan and lock digests, fixture ID and original byte digest, operation, configuration, phase, worker, block, and planned order for every slot. |
| Environment and build identities | Record host architecture, OS/kernel, CPU, compiler and flags, runtime and libraries, checkout revisions, clock and probes, and relevant run conditions. Compute actual interpreter, binding, and native library digests. |
| Invocation and observation records | Reconcile run, host, worker, block, sequence, fixture, configuration, operation, invocation index, elapsed and work counters, and measurement status. Detect missing, duplicate, malformed, out-of-plan, and mismatched records. |
| Artifacts, input bytes, and validation | Both operations in a pair bind to one artifact digest. Resolve the input digest through the corpus lock and verify the bytes. Check declared artifact size, whole-artifact consumption, exact reconstruction, and candidate/reference validation independently. |
| Failures and incomplete runs | Retain attempted work, a typed reason for unqualified records, and missing slots. Preserve the saved plan and completed evidence on a timeout or interrupted capture. Keep warm-ups outside competitive aggregates. |
| Checksums and derived summaries | Independently recompute digests, coverage, totals, and qualifying metrics. Publish checksums through a trusted channel with any shared bundle. Checksums establish consistency relative to the published manifest. Authenticity needs a separate mechanism. |

Start with the [Python pilot replay reader](../../conformance/replay_bundle.py)
and [independent Ruby reader](../../conformance/replay_bundle.rb). They currently
expect one input file and encode-only plan steps. Pilot replay bounds metadata
files to 8 MiB. At full coverage, retaining one artifact per encode invocation
as the pilot does would yield 202,176 artifact entries per host. Their SHA-256
hex strings alone would occupy more than 12 MiB. Review bounded streaming or
sharded verification before collecting a full run. Exercise the existing one-input
bundle alongside new positive and negative vectors when adding broader replay.

For the planned review gates and dependencies, see [measurement and publication](methodology.md)
and the [implementation review](review.md).
