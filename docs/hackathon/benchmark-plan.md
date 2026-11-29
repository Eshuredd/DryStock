# Benchmark and demonstration plan
CONFIDENTIAL. November 29, 2026. **Approved local comparison completed; live comparison remains unapproved and blocked.** Original historical artifacts were preserved.

## Completed local execution and remaining proof

- Before application edits: recorded source/working tree and official review hashes; ran118backend and50frontend tests; captured the original capacity audit.
- Matched replay: frozen original store and final candidate, saved valid real solver fixtures, identical22-request lifecycle/history workflow, four scenario cohorts plus two explicitly synthetic size cohorts. One metered and five uninstrumented timing replays per version/cohort:72local workflows and1,584successful handler requests.
- Measured per-operation bytes, modeled RU/WU, unique storage calls, uninstrumented local latency, API response equality and independent result validity. Raw commands, source/fixture hashes and all trade-offs are in [benchmark results](benchmark-results.md). No actual AWS consumed capacity was measured.
- Sample outcome:851->238modeled WU;116->109modeled RU. Small-custom RU rises16.67%; calls increase64->82and Moto timings are slower. An exploratory200,000-byte padding baseline failure is disclosed separately; the matched successful matrix stops at131,072added bytes.
- Existing source rules, quota/expiry/lease semantics and frontend authority remain covered. The final backend suite passes184cases with13schema-specific skips; frontend50tests, typecheck/lint/build pass.

Reproduce from the root with `rtk proxy .venv/Scripts/python.exe sam/hackathon_benchmark.py --repeats 5 --output docs/hackathon/evidence/implementation-candidate/reproduced-benchmark.json`. This loads the preserved baseline and saved fixtures and never contacts AWS. Preserve the recorded original output; use a new output path for reruns.

**Future live gate:** first recover health, obtain approved configuration/policy/log evidence and validate the target image. Agree a read/latency/error acceptance budget before a cloud A/B run; the local slowdown means latency acceptance cannot be presumed. Instrument actual ReturnConsumedCapacity and collect correct workflow outcomes at unchanged infrastructure settings only after explicit deployment/benchmark authorization. Counts/cost limits below remain proposals, not approval. [Readiness](deployment-readiness.md) lists blockers.

**Demo now supported:** show actual local storage layout, raw operation trace and identical plan/lifecycle responses; show851->238modeled WU beside unchanged independent validation and passing CAS/transaction rollback/lease tests. Disclose modeled capacity, increased calls, read regression and pending live evidence on-screen. A live speedup, bill saving or repaired health demo is not currently supported. Reserve final submission preparation from November30,22:30IST.

## Original reviewed plan and retained live protocol

## Evidence classes and claims
| Class | What it proves | What it does not prove |
|---|---|---|
| Verified current source | Operation/data-model mechanism and existing safeguards | Today's deployed image/configuration or latency |
| Historical live AWS evidence | October requests/logs occurred, including storage throughput failures | Current performance, current table mode or success of a future fix |
| Historical offline accounting | Item-size/operation model for a saved trace | DynamoDB's exact burst/partition/retry algorithm, live error rate or latency |
| New approved offline evidence | Candidate preserves contracts and lowers modeled equal-workload work | Actual AWS billing/performance |
| New approved live before/after | Measured AWS consumed capacity, correctness and latency under recorded conditions | Arbitrary future traffic, a service SLA or measured carbon emissions |

Every output must carry the evidence class, source/build digest, configuration snapshot/time, scenario hash, workload trace ID, run ID and sample count. Redact endpoints/identities/session tokens and sensitive payloads before publication. Do not quote modeled avoided material loss as actual customer savings.

## Existing baseline, not newly measured
Historical offline `artifacts/cloud-update/capacity-audit.json`:

| Route/stage | Modeled RU | Modeled WU |
|---|---:|---:|
| Initial state GET | 2 | 8 |
| First generation | 2 | 103 |
| Generated state GET | 5 | 20 |
| Generated history GET | 9 | 20 |
| Approve/complete/disrupt/reset (each) | 5 | 86 |

The model used approximately7,322-byte initial STATE and19,714-byte generated STATE. IDs/timestamps/input alter exact sizes. Paced three-visitor/five-cycle demand was9,870 WU over468 seconds; its small-counter counterfactual5,427 WU remained above5 WCU on average. Counterfactuals are not implemented outcomes. Historical two warm Lambda durations214.50/105.74ms and204 MB high-water mark are tiny samples, not p95/cold-start or right-sizing evidence. The29-case solver suite measures fictional modeled benefit; retain it as a correctness/quality baseline only.

## Primary hypotheses and success gates
- Quota/lease UpdateItem write cost should depend on small control record size rather than full plan payload size. Structural target: META stays<=1 KiB including keys/attribute names for all supported scenarios. One normal nontransactional META write then costs1 WU; measure actual result.
- Approval/status changes should not write an unchanged immutable RESULT. Completion/disruption still write changed scenario data; do not claim constant total business-work size.
- Total consumed WU per **successful complete workflow** decreases at identical inputs, command order and user behavior. Count failures/retries too; a design that rejects work is not an optimization.
- All validator/CAS/epoch/quota/expiry/authority invariants pass. Zero lost updates/partial commits in the specified deterministic tests is a test outcome, not a universal correctness proof.
- Set latency/error targets from the healthy baseline and intended workload **before** candidate measurement. Reject material regressions even if WU falls. No improvement percentage is predetermined.

## Workload matrix
Freeze a seeded trace before implementing. Use fictional, newly created test sessions only. Never enumerate existing sessions.

| Axis | Cases |
|---|---|
| Scenario | Original sample; disrupted sample; small valid custom; maximum supported valid input |
| State | Before generation; generated draft; approved; several completions; disrupted; reset/new epoch |
| History | 0/1/5/20 generations within compute quota; forced page-boundary offline fixture |
| Visitors | Serial1; concurrent2; then3 only if approved and capacity/quotas allow |
| Mix | Read-heavy navigation; complete planner workflow; conflict/lost-ack failure cases separately |
| Invocation | Cold and warm cohorts labelled separately; no deliberate environment churn without approval |

Success-path trace: create session →GETstate →generate →authoritative GETstate →approve →GETstate →complete →GETstate →disrupt →GETstate →regenerate →GETstate →reset →GETstate. Record actual frontend history requests separately, including navigation. Keep session/compute quotas intact; use enough fresh sessions rather than reset to bypass limits. Same selected Region, memory/timeout/concurrency, API rate controls, capacity mode, client network and datasets across a primary comparison.

## Measurements
| Metric | Collection and interpretation |
|---|---|
| DynamoDB calls/bytes | Per-route operation names, attempt count, item sizes before/after, transaction member count; never log raw payload/token |
| Actual RU/WU | ReturnConsumedCapacity=TOTAL on approved instrumented operations, aggregate full workflow; record failed operations/retry overhead and reconcile with table metrics |
| Service pressure | ConsumedRead/WriteCapacityUnits, read/write throttle events and relevant throttle reasons; separate table/partition/configured maxima where observable |
| Latency | Client end-to-end, API integration, Lambda duration/billed duration; phase times model-build/solve/baselines/validation/storage/hydration; p50/p95 with n and uncertainty |
| Cold start | InitDuration where present, cold/warm identification, package digest/size; missing InitDuration is not zero |
| Correctness | Same scenario/objective/validity, plan lifecycle, event/history consistency, stale-write conflicts, successful workflows, no duplicate command effects |
| Reliability | Intended401/409/429 versus unexpected5xx; failed-admission lease duration; ambiguous-result recovery; success denominator includes all offered requests |
| Frontend | History calls, transferred bytes, authoritative refresh count and meaningful task completion time |
| Cost | Fresh regional rate source/date; provisioned capacity-hours versus usage-priced requests; Lambda GB-seconds +logging/transfer; credits/free allowances shown separately |
| Sustainability proxy | Writes, bytes stored/transferred and compute GB-seconds per correct workflow; do not translate into CO2 without defensible emissions data |

**Accounting reference:** [AWS read/write operations](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html). Normal writes round full item size to1 KiB; transactional writes consume twice corresponding per-item units. UpdateItem uses larger before/after size even for one attribute. Strong reads round to4 KiB; Query charges bytes read. Projection/filtering alone does not remove underlying read work. Capture size and actual capacity instead of inferring savings from response bytes.

## Execution stages and sample discipline
1. **Offline first:** run existing suites and new meaningful contract/concurrency/fault checks; no AWS credentials/client in offline harness. Replay the same accounting trace for baseline and candidate, recording all attempted operations. No repeated expensive solver runs solely to generate capacity data; reuse independently validated identical fixture outputs where measuring storage, and label reuse.
2. **Functional live smoke, separately approved:** verify health/configuration, one fresh-session workflow baseline and candidate. Obtain operation-level capacity evidence before any load. Stop on unexpected errors, resource identity/config drift or correctness failure. Do not automatically replay a failed POST.
3. **Bounded live comparison, explicitly approved:** suggested ceiling for approval is <=20fresh sessions,<=40 computations and<=1,000total requests **across both versions**,<=20 minutes, initially<=0.5 request/s with2 visitors. Include gateway/malformed/probe traffic in counts. These limits are a proposal, not authorization or a proven safe load. Respect existing global quotas and pause if remaining allowance is unknown. Owner supplies a maximum spend; calculate worst-case request/compute budget from fresh rates before execution.
4. **Statistical extension only if needed/approved:** enough matched route samples for stable median/p95. A20 session pilot may not supply enough tail observations, especially per cohort; publish raw n and interval/bootstrap method, or label exploratory and omit p95 claims. Additional runs need revised quota/spend approval. Never manufacture p95 from two warm invocations.

Do not use the existing quota-exhaustion smoke script by default: it deliberately consumes session limits. Do not change capacity/throttle/memory between A/B to improve a persistence-only result. For the fallback experiment, deliberately change only billing mode and state that WU per operation is expected to remain unchanged.

## Concurrency/failure evidence
Use deterministic synchronization in tests, not timing sleeps as proof: two requests load the same HEAD version; release both commits; assert one success and one conflict, with coherent HEAD/status/history. Inject every storage boundary including a committed write with lost HTTP acknowledgment. Verify no partial history after transaction failure, no orphan visibility, no quota replenishment, no cross-session access, and no stale UI execution. Test concurrent final quota admissions and owned lease release. Run real DynamoDB integration only after explicit approval; local doubles do not establish distributed AWS behavior.

## Record and compare
Preserve raw machine-readable samples and a human-readable run manifest. No editing historical results in place. Report before/after medians, tails where supported, capacity totals and error counts with exact denominators. Compute relative change only from matching observed samples: `(before-after)/before`; label metric, units, cohort and uncertainty. Include regressions and changed operation counts. Avoid mixing simulated rejections with real503 s.

## <=180 second demonstration
| Time | Screen/story |
|---|---|
| 0–20 s | DryStock workflow and actual official-skill finding/provenance |
| 20–50 s | Healthy before baseline: same planner action, large counter item and measured capacity/error evidence |
| 50–90 s | Focused data-model diff: small META, immutable RESULT, preserved CAS/atomic metadata |
| 90–135 s | Same workflow after; measured capacity chart and honest latency/error/sample counts |
| 135–165 s | Stale concurrent operation rejected; validator and history/expiry protections still pass |
| 165–180 s | Actual outcome and limitations; project/code link and recommendation-to-change connection |

Export a public-safe chart from actual results after approval. Keep raw review ledger local; share a curated invocation excerpt without credentials, infrastructure identifiers or full unremediated findings. The public video must be on a host accepted by the official Terms. Publishing/upload/submission are separate actions, not performed here.
