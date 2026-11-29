# Measurement and publication

The [suite plan](plan.json) records the proposed run settings. The local
[encode pilot](../../research/experiments/README.md#run-the-gzip-and-zstandard-encode-pilot)
implements a narrower design with one input, two levels, and one timed operation.
The matrix, decode timing, and publication rules below describe the proposed
suite. The [evidence record](evidence.md) tracks implementation and verification.

## Workload and scope

| Dimension | Value |
| --- | --- |
| Input | 36 generated variants, six from each fixture family |
| Byte sizes | 4,096, 65,536, and 1,048,576 |
| Configurations | gzip 1, 6, and 9 through CPython/zlib, Zstandard 1, 3, and 9 through libzstd |
| Host targets | Native Linux x86-64 and native macOS ARM64, reported independently |
| Operation | In-memory encode, then in-memory decode of the resulting whole artifact |
| Codec state | Fresh for every operation, one codec thread, no external dictionary |

Each smaller file is a prefix of the corresponding larger variant. The matrix
samples several compressibility and structure regimes with controlled byte
lengths. It supports conclusions about these fixtures, levels, builds, and
hosts. It contains no production corpus, archive operations, streaming file I/O,
or memory and energy measurements. A host comparison also reflects toolchain,
runtime, OS, and hardware differences.

## Run order and coverage

Each host runs 12 serial worker processes, with two warm-up blocks and eight
measured blocks per worker. Every block covers all 108 inputs and six
configurations. Use the saved seed to order fixtures and counterbalance
configuration positions. For each fixture and block, each configuration
occupies each of the six positions twice across the 12 workers. Save the full
schedule before capture, and retain actual sequence alongside planned sequence.
Seed use, deterministic order generation, and timeout values require
implementation and review before a full run. Keep the order and workload fixed
once a run starts.

| Per-host accounting | Warm-up | Measured |
| --- | ---: | ---: |
| Blocks across workers | 24 | 96 |
| Fixture/configuration batches | 15,552 | 62,208 |
| Invocations per batch | 1 | 3 |
| Encode/decode invocation pairs | 15,552 | 186,624 |
| Individual operation attempts at full coverage | 31,104 | 373,248 |

A pair corresponds to one encode and one decode attempt. A failure may prevent
the second attempt. Preserve the planned slot and the reason it was skipped.
The corpus materializes to 40,255,488 bytes. Estimate artifact and metadata
storage from a representative smoke run before scheduling the full matrix.
Each host repeats the corpus at every configuration and in every invocation,
so corpus size alone provides little guidance on the final bundle size.

## Timing and correctness

Start and stop the monotonic clock around each operation. Include new codec
state, allocations performed by the path, and full stream or frame completion.
Stage the original bytes and the encoded artifact before their respective
intervals. Measure the actual codec path for each configuration. Record clock
implementation and nominal resolution, probe back-to-back timestamps per
worker, and retain zero-duration or regressed readings as unqualified evidence.
Keep validation, hashing, logs, and filesystem writes outside the timed
intervals.

Whole-artifact completion and exact reconstructed bytes are required for both
decode paths. Use the candidate's bounded whole-artifact decoder inside the
timed decode. Check the candidate result and run the reference after timing:
libdeflate for gzip and the separate frame-by-frame libzstd path for Zstandard.
The Zstandard reference uses the same native library as the candidate. Report
that relationship when describing cross-checks.

| Metric | Computation |
| --- | --- |
| Encoded size | Total compressed artifact bytes, including framing |
| Compression ratio | Sum of original bytes divided by sum of artifact bytes for the selected qualified scope |
| Serial encode throughput | Sum of original bytes divided by sum of eligible encode time in seconds |
| Serial decode throughput | Sum of reconstructed bytes divided by sum of eligible decode time in seconds |
| Latency | Per-invocation elapsed nanoseconds for each operation, summarized with the estimator named |
| Correctness and coverage | Expected, attempted, qualified, and failed or missing counts with reasons |

Use paired slots when comparing configurations. If a required measurement or
whole-artifact check is missing or fails, retain all available evidence and
withhold the complete comparison for the affected scope. Report metrics by
host, fixture family, and byte size. The existing IBS-0004 pilot score uses
gzip-6 as its reference and weights encode throughput and compression ratio
equally. Any suite scoring profile, reference configuration, weighting, and
tie rule need a separately reviewed definition.

## Uncertainty and publication

Use the worker as the replication unit. Blocks and invocations within a process
contribute to that worker's estimate. Keep the paired observations together;
overlapping runs, serial drift, and shared host conditions can still create
dependence. Size variants from the same generated input are also related.
Report worker counts, host conditions, declared estimands, interval procedures,
and treatment of incomplete slots with any comparison.

The [blocked timing simulation](../../research/measurement-methodology.md#seeded-coverage-experiment)
found 90.22% coverage for a nominal 95% worker-level interval under centered
exponential heterogeneity, compared with 64.28% when ignoring worker clustering
in that scenario. The 5,000-repetition simulation characterizes the pilot's
assumptions. Before publication, compare coverage and
interval width for plausible distributions and effect sizes, review the
selected procedure and stopping rule, and obtain complete matched data from
clean checkouts on both target hosts. Publish the raw evidence, qualified
coverage, and the limits of the fixed-host synthetic workload alongside the
derived results.
