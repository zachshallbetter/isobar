# Reproducible v1 benchmark

Compare gzip and Zstandard on the same input bytes, on each host independently. The
[plan](plan.json) fixes 36 synthetic fixture variants at three sizes, six compression
configurations, and two native host targets. The corresponding single-input
[encode pilot](../../research/experiments/README.md#run-the-gzip-and-zstandard-encode-pilot)
provides the evidence and replay paths to extend.

| Document | Contents |
| --- | --- |
| [Measurement and publication](methodology.md) | Full matrix, run order, timing boundaries, qualification, metrics, and publication criteria |
| [Evidence and verification](evidence.md) | Executed checks, prior evidence, reproduction commands, and proposed suite replay bindings |
| [Implementation review](review.md) | Draft tickets, dependencies, and reconciliation of issues #1–6 |

## Materialize the corpus

From the repository root, run with Python 3.10 or later. The command regenerates
and verifies all 108 SHA-256 digests offline before writing to a new directory.
Omit the output argument to verify without writing files.

```sh
python3 -B benchmarks/reproducible-v1/materialize.py /tmp/isobar-reproducible-v1-inputs
```

The [corpus lock](corpus.lock) lists every byte length and digest. Each family has
six deterministic variants. Repeated inputs contain a variant-specific motif,
logs and JSONL model recurring fields, binary records use little-endian integers,
mixed inputs alternate zero and pseudorandom blocks, and entropy inputs come from
SHAKE-256. Text and binary workloads are cut at the exact byte size, including
partial final records. Inputs are generated from source in this directory with
no downloaded or third-party data. Treat size variants within one family and
variant as related when analyzing results.

## Build and identify the codecs

Use [implementations.lock](implementations.lock) to check out the exact source
revision for each dependency. Use native Linux x86-64 and macOS ARM64 hosts.
From a directory containing the four checkouts named `cpython`, `zlib`,
`libdeflate`, and `zstandard`, use the following build recipe.

```sh
set -e
build_sources=$(pwd -P)
(
  cd "$build_sources/zlib" &&
  CFLAGS=-fPIC ./configure --static &&
  make
)
(
  cd "$build_sources/cpython" &&
  ZLIB_CFLAGS="-I$build_sources/zlib" \
  ZLIB_LIBS="$build_sources/zlib/libz.a" \
  ./configure &&
  make
)
cmake -S "$build_sources/libdeflate" -B "$build_sources/libdeflate/build" \
  -DCMAKE_BUILD_TYPE=Release \
  -DLIBDEFLATE_BUILD_GZIP=OFF -DLIBDEFLATE_BUILD_STATIC_LIB=OFF
cmake --build "$build_sources/libdeflate/build"
make -C "$build_sources/zstandard/lib" libzstd
benchmark_python="$build_sources/cpython/python"
if [ -x "$benchmark_python.exe" ]; then
  benchmark_python="$benchmark_python.exe"
fi
"$benchmark_python" -c 'import sys, zlib; print(sys.version); assert zlib.ZLIB_RUNTIME_VERSION == "1.3.1"'
```

Record source revisions, actual build commands, compiler versions, and SHA-256
digests of the interpreter, zlib extension, libdeflate and libzstd. Record CPU,
OS and kernel, run conditions, and clock metadata per host. The source lock
specifies source and build inputs. Each host supplies its own compiled artifact
digests.

## Execute and qualify the comparison

- For each host, use 12 fresh serial workers. Each block visits every fixture
  and configuration. Precompute a seeded fixture order and cycle the six
  configuration positions across workers so every configuration occupies each
  position equally for a given fixture and block. Persist the complete
  schedule before starting the workers and retain the actual order.
- For each invocation, encode once and time decoding the exact artifact from
  that encode. Both intervals cover fresh codec state, allocation, and the
  full operation through completion. Input staging, hashing, exact-byte
  validation, reference decoding, and writing evidence are outside the
  intervals. Save elapsed nanoseconds, artifact bytes and validation results.
- Match observations by host, worker, block, fixture and invocation. Bind each
  observation to its planned operation and configuration, input digest, and
  artifact digest. Retain warm-ups, failures, clock probes, and missing slots.
  A complete comparison requires the planned matched slots and exact
  reconstruction through both decoder paths. Gzip uses libdeflate for the
  reference path. Zstandard uses a separate frame-by-frame path through the
  same libzstd build.
- Report serial encode and decode throughput from summed bytes and time, and
  show latency, output size and validation by fixture family and size. Show
  per-host paired effects with workers as the replication unit. Treat repeated
  invocations within workers as within-worker measurements. Calibrate interval
  coverage under skewed worker effects before publishing comparative
  intervals or rankings. Keep the worker count fixed and report incomplete
  coverage and its cause.

The materializer is runnable today. The multi-input launcher, timed decode
worker and suite replay extensions are proposed in the
[implementation review](review.md).
