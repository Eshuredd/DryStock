# Persistence benchmark results

November 29, 2026. **Local Moto execution; all capacity numbers are modeled. Actual AWS consumed capacity was not measured.**

The original store was frozen before application edits at commit `fbdaa3825426b9a8ce4b941c8a0ea4e66dff1adc`. The original capacity audit and regression results were captured before edits. This matched matrix replays that frozen original and the candidate locally after implementation. Both use the same saved scenarios, validated solver outputs, fixed clock, workflow and API contracts.

## Final AWS functional validation — capacity remains modeled

The final deployed candidate passed a single bounded live v2 workflow and legacy continuation/isolation. One health request took 2.43 seconds; the first approved generation took 3.64 seconds API end to end with solver-reported 1.347 seconds. Returned plan and three baselines independently validated; approval/completion and state/history matched. Final phase had zero observed HTTP errors/throttles. These samples are not a matched AWS latency/capacity comparison, and internal SDK retries were not measured. The local 72.03% modeled sample write-unit reduction below is unchanged and is not actual ReturnConsumedCapacity. No persistence benchmark was rerun. [Final release evidence](final-release-results.md).

## Latest live recovery status

The approved compatibility rollback also returned HTTP 503 on its single health check. Combined usage is 13 API requests, one session and one computation. No additional workflow or consumed-capacity measurement occurred. New local startup profiles investigate a pre-existing initialization issue; they do not repeat or supersede the persistence benchmark. [Recovery investigation and startup evidence](rollback-and-initialization-investigation.md).

## November 30 live validation status

Phase B performed one successful live legacy workflow. Phase C deployed the candidate, then stopped at its first health request (HTTP 503). No candidate v2 workflow or actual ReturnConsumedCapacity measurement occurred. Combined usage is 12 API requests, one session and one computation. The 72.03% reduction below remains local modeled evidence; it is not a measured AWS result. Same-window Lambda initialization-timeout evidence does not supply a controlled before/after latency comparison. [Deployment outcome and sanitized raw evidence](release-phase-c.md).

## Modeled units per successful 22-request workflow

| Scenario | Synthetic added bytes/result | Baseline WU | Candidate WU | WU reduction | Baseline RU | Candidate RU | RU change |
|---|---:|---:|---:|---:|---:|---:|---:|
| sample | 0 | 851 | 238 | 72.03% | 116 | 109 | -6.03% |
| small-custom | 0 | 341 | 154 | 54.84% | 54 | 63 | +16.67% |
| maximum-cardinality | 0 | 1,592 | 416 | 73.87% | 218 | 207 | -5.05% |
| disrupted | 0 | 825 | 238 | 71.15% | 112 | 109 | -2.68% |
| sample | 65,536 | 3,667 | 496 | 86.47% | 484 | 411 | -15.08% |
| sample | 131,072 | 6,483 | 752 | 88.40% | 852 | 699 | -17.96% |

Every comparison returned identical JSON values after normalizing random plan IDs. The workflow creates a session, enters a scenario, generates, approves, completes a task, disrupts, regenerates and resets, with state and full-history refreshes after each stage. Both generated results pass the unchanged independent validator.

There are 6 cohorts x 2 versions x 6 replays = **72 successful local workflows / 1,584 successful handler requests / 144 validated generation outcomes**. One replay per version/cohort meters capacity; five separate uninstrumented replays measure local latency. All offered requests in this matrix succeeded; expected rejection/failure tests are separate.

The maximum-cardinality fixture has 30 lots, 6 workers, 3 forklifts, 6 tarps and 6 bays; only two lots are exposed. It exercises input cardinality and storage, not worst-case solver complexity. Added runtime strings are synthetic size fixtures, not expected production plan growth. Saved real solver outputs are reused; every save still validates them.

## Local latency and operation overhead

These are medians of the sum of handler request times across five local workflows. They include Python, Moto, validation and hydration; exclude network, Lambda, cold starts, real solver execution and metering probes. Serial baseline-then-candidate ordering and tiny samples limit inference. No p95 or AWS speed claim is made.

| Scenario / padding | Baseline median ms | Candidate median ms | Change | Storage calls baseline -> candidate |
|---|---:|---:|---:|---:|
| sample / 0 | 168.07 | 191.67 | +14.04% | 64 -> 82 |
| small-custom / 0 | 137.32 | 172.53 | +25.64% | 64 -> 82 |
| maximum-cardinality / 0 | 175.61 | 213.37 | +21.51% | 64 -> 82 |
| disrupted / 0 | 152.21 | 199.67 | +31.19% | 64 -> 82 |
| sample / 65,536 | 199.02 | 233.81 | +17.48% | 64 -> 82 |
| sample / 131,072 | 252.75 | 290.04 | +14.75% | 64 -> 82 |

**Measured regression:** candidate local timings are slower in every cohort, and storage API calls increase from 64 to 82 (28.1%). Small-custom RU increases 16.7%; individual sample reads also increase at some lifecycle stages. The candidate exchanges write amplification for hydration overhead. Live latency/read-capacity acceptance remains a release gate; lower WU does not override a failed latency or correctness gate.

## Sample route accounting

| Stage | WU before | WU after | RU before | RU after |
|---|---:|---:|---:|---:|
| create | 9 | 19 | 0 | 0 |
| scenario | 24 | 19 | 2 | 2 |
| initial:state | 8 | 1 | 2 | 2 |
| initial:history | 8 | 1 | 3 | 3 |
| generate | 103 | 48 | 2 | 2 |
| generated:state | 20 | 1 | 5 | 5 |
| generated:history | 20 | 1 | 9 | 6 |
| approve | 86 | 21 | 5 | 5 |
| approved:state | 20 | 1 | 5 | 5 |
| approved:history | 20 | 1 | 9 | 6 |
| complete | 86 | 21 | 5 | 5 |
| completed:state | 20 | 1 | 5 | 5 |
| completed:history | 20 | 1 | 9 | 6 |
| disrupt | 86 | 23 | 5 | 5 |
| disrupted:state | 20 | 1 | 5 | 6 |
| disrupted:history | 20 | 1 | 9 | 7 |
| regenerate | 148 | 50 | 5 | 6 |
| regenerated:state | 19 | 1 | 5 | 6 |
| regenerated:history | 19 | 1 | 11 | 10 |
| reset | 79 | 23 | 5 | 6 |
| reset:state | 8 | 1 | 2 | 2 |
| reset:history | 8 | 1 | 8 | 9 |

Creation is more expensive (9 -> 19 WU) because STATE and META initialize atomically. Every normal split request-counter/lease write remains one modeled WU. Each lifecycle transaction also advances META.stateVersion for two WU, using the existing UpdateItem permission and preserving the atomic control/expiry/lease fence.

## Item sizes

Maximum META observed across the entire matrix, including owned leases: **191 modeled bytes**, below the 1 KiB target. Numbers include key/attribute bytes; numeric encoding is approximate. Final sample records after reset:

| Version | Record | Modeled bytes |
|---|---|---:|
| baseline | PLAN | 12,383 |
| baseline | PLAN | 11,084 |
| baseline | STATE | 8,165 |
| candidate | META | 135 |
| candidate | PLAN | 271 |
| candidate | PLAN | 271 |
| candidate | RESULT | 12,261 |
| candidate | RESULT | 10,962 |
| candidate | STATE | 8,162 |

The final STATE still holds the mutable scenario and newest 30 events. It is not constant-sized. RESULT contains the unchanged plan, three baselines, original scenario and execution metadata; PLAN stores mutable lifecycle metadata only. Raw per-operation before/after sizes and transaction members are in the JSON.

## Model and interpretation

Writes round the larger full before/after item to 1 KiB; transactional writes use twice that amount. Strong GetItem rounds each item to 4 KiB; Query rounds aggregate bytes read. Instrumentation probe reads are excluded; calls and modeled units represent the actual adapter operations. Transaction members share a call ID so they are not counted as separate network calls. Failed-operation capacity, SDK retries, partitions, burst credit and real throttling are not modeled. No live ReturnConsumedCapacity values were collected.

The source declares fixed provisioned capacity. Fewer WU do not directly lower that fixed capacity-hour bill. These results demonstrate lower work per correct workflow and a possible throughput benefit; they do not prove lower AWS charges, zero throttling, production latency, carbon reduction or customer savings. See [AWS accounting](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html).

An exploratory original-store replay with 200,000 synthetic padding bytes failed at approval with a local ValidationException/503. It is preserved separately, not counted as a successful savings result, and is not evidence of a live AWS failure. The matched matrix therefore stops at 131,072 added bytes. Candidate structural tests separately pass at 200,000 bytes.

A superseded standalone-ConditionCheck experiment is retained separately. It is not the final candidate: it required an additional IAM action and was replaced with a conditional control-version Update.

## Reproduce and inspect

Run from the repository root with existing local test dependencies:

```powershell
rtk proxy .venv/Scripts/python.exe sam/hackathon_check.py candidate backend
rtk proxy .venv/Scripts/python.exe sam/hackathon_check.py candidate frontend
rtk proxy .venv/Scripts/python.exe sam/hackathon_benchmark.py --repeats 5 --output docs/hackathon/evidence/implementation-candidate/reproduced-benchmark.json
rtk proxy .venv/Scripts/python.exe sam/hackathon_report.py
```

The saved baseline test log records the pre-edit run. Reproduce frozen-source storage behavior with hackathon_benchmark.py. The baseline check and preservation commands refuse to overwrite existing baseline evidence.

- [Raw matched measurements](evidence/implementation-candidate/persistence-benchmark.json)
- [Frozen-original replay extraction](evidence/implementation-baseline/persistence-baseline-replay.json)
- [Saved scenarios and real solver outputs](evidence/implementation-baseline/benchmark-fixtures.json)
- [Original pre-edit capacity audit](evidence/implementation-baseline/capacity-audit.json)
- [Exploratory failed size point](evidence/implementation-candidate/exploratory-large-payload-failure.json)
- [Pre-edit Git/source/review manifest](evidence/implementation-baseline/manifest.json)

Python 3.14.6; Moto 5.2.3; boto3 1.43.111. Recorded UTC: 2026-11-29T15:26:40.722016+00:00.

Frozen source SHA-256: `d25f037ae4e0b385aaef7bcb6b2d877f73916ae0b77b5b3a448d320c00962318`.

Measured candidate dynamo.py SHA-256: `14ef85dc9a8dc6c1065a3a7a4ef5600ec351b43277afa66345c3d0dd90429b95`.

Fixture SHA-256: `3ea9e4968a69f67b6009359cd958a57efaabd7fecbe3b949675992dfbd3a58ca`.
