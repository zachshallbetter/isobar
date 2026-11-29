# Implementation review

Proposed against `main` at `487dd97`. The plan, source and corpus locks, and
corpus generator are ready for review. The work below covers benchmark capture,
verification, analysis, and publication.

The [evidence record](evidence.md) lists checks already run and the current
verification gaps. The [methodology](methodology.md) defines the proposed
full matrix and reporting criteria.

## Implementation order

1. Review the locked corpus and build recipes, then add configurable codec
   levels and timed decode with focused timing and reconstruction checks.
2. Implement schedule capture and independent replay together. Exercise a
   small matrix with both readers, including interruption, missing slots,
   changed artifacts, and preserved pilot compatibility.
3. Calibrate the interval procedure while the runner is being developed.
   Freeze the report estimands, fixed stopping rule, and host procedure before
   collecting full-run measurements.
4. Reproduce on both native targets, verify complete scope and qualifiers,
   and publish the comparative report with the retained evidence.

| Draft ticket | Acceptance |
| --- | --- |
| Lock the suite and corpus | A clean checkout generates the 108 files offline and verifies every locked length and digest. The suite identifies native host targets, codec levels, and exact build sources. |
| Time configurable encode and decode operations | All six configurations use the declared timing boundary. Every decode receives the corresponding encoded artifact. Failed, zero-duration, and incorrect runs produce explicit evidence. |
| Capture and bind the planned suite | Save the schedule before capture. Record every attempted slot with its operation, configuration, input digest, artifact digest and build identity. Record actual order and preserve partial captures. |
| Verify complete multi-input replay | Python and Ruby agree on the qualified slots and totals. Both reject changed digests, swapped artifacts or configurations, missing or duplicate slots, and incomplete reconstruction. Existing pilot evidence still replays. |
| Calibrate paired performance intervals | Simulate skew and heterogeneous worker effects, report empirical coverage and interval width, and document the estimator, fixed stopping rule and incomplete-pair policy. |
| Reproduce on both native hosts | Run from clean checkouts on Linux x86-64 and macOS ARM64 with recorded toolchains and binary digests. Match the declared matrix on each host, and independently replay the retained artifacts and observations. |
| Publish the versioned benchmark report | Show coverage, encoded size, encode/decode throughput and latency, and exact reconstruction by family, size and host. Tie qualified comparisons to evidence and state the synthetic corpus and fixed-host generalization limits. |

## Existing issues

| Issue | Evidence on main | Disposition for review |
| --- | --- | --- |
| [#1](https://github.com/zachshallbetter/isobar/issues/1) | [PR #8](https://github.com/zachshallbetter/isobar/pull/8) adds the trusted gzip worker, timing boundary, round-trip gate, and worker supervision. | Ready for closure review at its single-operation scope. |
| [#2](https://github.com/zachshallbetter/isobar/issues/2) | [PR #9](https://github.com/zachshallbetter/isobar/pull/9) connects worker records to independent Python and Ruby readers. [PR #15](https://github.com/zachshallbetter/isobar/pull/15) adds planned pilot replay. | Ready for closure review at its draft evidence scope. Canonical identity and signing remain separate work. |
| [#3](https://github.com/zachshallbetter/isobar/issues/3) | [PR #10](https://github.com/zachshallbetter/isobar/pull/10) exercises full gzip and Zstandard artifacts through candidate and reference paths, including partial-output failures. | Ready for closure review at its fixture scope. |
| [#4](https://github.com/zachshallbetter/isobar/issues/4) | [PR #11](https://github.com/zachshallbetter/isobar/pull/11) adds the blocked timing pilot and simulations. The archived Linux run used ARM64 QEMU; simulated coverage was 90.22% under centered exponential heterogeneity for the nominal 95% interval. | Pilot implementation landed. Carry native reproduction and interval calibration into the suite. |
| [#5](https://github.com/zachshallbetter/isobar/issues/5) | [PR #12](https://github.com/zachshallbetter/isobar/pull/12) adds independent qualified scoring. [PR #14](https://github.com/zachshallbetter/isobar/pull/14) adds Zstandard ratio replay, and [PR #15](https://github.com/zachshallbetter/isobar/pull/15) verifies the pilot plan and artifact digests. | Replay work landed. Keep comparative publication gated on uncertainty review. |
| [#6](https://github.com/zachshallbetter/isobar/issues/6) | [PR #13](https://github.com/zachshallbetter/isobar/pull/13) adds aggregate-only import for pinned lzbench and TurboBench reports. | Ready for closure review at its import scope. Confirm the redistribution review if representative upstream fixtures are added. |
