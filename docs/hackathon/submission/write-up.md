# DryStock: reducing repeated DynamoDB writes while preserving transactional safety

DryStock schedules material-protection work in a simulated recycling yard before a rain deadline. CP-SAT assigns workers, forklifts, tarps and covered storage; three greedy strategies provide comparisons. Operators approve a draft, attest task completion and replan when conditions change. Weather, prices and loss estimates are fictional; the application is a functioning AWS-deployed scheduling/workflow system.

For AWS **Let the Agent Review You**, we improved the existing application rather than adding services. The result is **72.03% fewer modeled DynamoDB write units in an identical local sample workflow**, followed by a successful bounded AWS deployment and functional validation. Actual AWS consumed-capacity savings were not measured.

## The official review and the recommendation

We invoked the actual AWS Agent Toolkit **`aws-well-architected-review`** skill. It reviewed **261 best practices** across framework foundations and all six pillars, producing **14 consolidated findings**. We preserved its invocation and review evidence. Coverage describes the review; it is not an AWS certification or a claim that every finding is resolved.

Two related findings identified repeated persistence work: frequently updated request/compute counters and leases shared a large session item with planning data, while lifecycle transitions copied unchanged plans, baseline comparisons, scenarios and execution metadata. Even generated-state GETs incurred a counter write against that large item.

We selected this recommendation because the data-access cost was measurable and the correctness risk was substantive. A smaller write would be a poor improvement if it allowed stale commands, stranded leases, partial history or quota bypasses. The goal was a bounded access-pattern change with the existing safety guarantees.

## Implementation in the same table

Before the change, STATE carried mutable state, control fields and the current planning payload; PLAN history duplicated full results. In v2:

- **META** holds counters, the owned lease, expiry and the matching state version.
- **STATE** retains the mutable scenario, bounded events, lifecycle metadata and result pointer.
- **PLAN** stores compact history/lifecycle metadata and a result pointer.
- **RESULT** stores the validated plan, three baselines, original scenario and execution metadata once.

RESULT publication remains inside the state/history transaction. Revision compare-and-swap, atomic control-version advancement, owned/unexpired leases, quotas, session isolation and application-enforced expiry remain. Independent output validation still runs. APIs hydrate the existing response shape so consumers continue reconciling authoritative state and history.

Existing v1 sessions keep their layout until normal expiry; compatible binaries support both versions. We retained transactions rather than reducing their guarantees to improve a benchmark. STATE still rewrites its current scenario/events, and full history hydration remains: this is a deliberately bounded normalization.

## Before-and-after evidence

The frozen baseline and candidate use identical scenarios, saved valid solver results and a 22-request persistence workflow. Six cohorts, two versions and six replays each produced **72 successful local workflows / 1,584 successful local handler requests** with equal normalized responses.

| Local sample metric | Before | After |
|---|---:|---:|
| Modeled write units per workflow | 851 | 238 |
| Modeled read units per workflow | 116 | 109 |
| Storage API calls | 64 | 82 |
| Moto median workflow time | 168.07 ms | 191.67 ms |
| Generated-state GET counter-write units | 20 | 1 |

The whole sample workflow models **72.03% fewer write units**. Generated-state GET quota accounting models **95% fewer write units**, while that request's modeled read units remain **5 → 5**. These are local item/operation accounting results, **not actual AWS ReturnConsumedCapacity**.

Hydration has a cost. Calls increase, every measured local persistence cohort is slower, and the small-custom scenario's modeled reads increase **54 → 63 (+16.67%)**. Sample median latency rises **14.04%**. These timings exclude real network, Lambda cold starts and solver execution. We disclose the overhead rather than presenting reduced writes as universal speed or bill savings. Existing provisioned charges were not reduced.

## Correctness and deployment recovery

Both corrected Python 3.12 images passed **188 backend tests**, with 13 existing skips per image. The saved frontend suite passed **50 tests**. Coverage includes deterministic results, independent validation, revision conflicts, transaction failure/rollback, owned lease expiry, local concurrent-command races, hydration, lifecycle transitions and v1/v2 compatibility.

The release exposed an initialization problem that historical original-image logs showed before the persistence change. Both candidate and compatibility health checks had returned 503, so blaming persistence alone would have been unsupported. We stopped traffic, used an approved compatibility rollback and investigated locally.

The narrow correction moved CP-SAT and OR-Tools version imports into computation functions. Matched local Python 3.12 candidate module initialization fell **653.40 → 212.41 ms**, approximately **67.5%**. That work moves into the first computation; total local initialization-plus-computation stays around 0.7 seconds. It does not prove an AWS cold-start improvement.

We then used compatibility-first deployment again, immutable image tags and strictly verified image-only CloudFormation changes. The corrected candidate reached **UPDATE_COMPLETE**, Lambda was **Active/Successful**, and **all nine existing resource identities** were preserved. No new service/table, IAM grant, capacity/billing-mode change or frontend deployment was used.

## What passed live on AWS

One health request returned **200 in 2.43 seconds**. One fresh v2 session generated a result with reported status **OPTIMAL** in **3.64 seconds API end to end**, including a reported solver time of **1.347 seconds**. We independently checked the plan and all three baselines against the initial authoritative scenario, approved it, completed one task and reconciled state/history exactly. The existing legacy session continued before expiry and remained unchanged after the new workflow, supporting isolation.

This final phase used **15 requests, one session and one computation**, with zero observed HTTP errors/throttles and no retries. Internal SDK retries were not measured. The v2 layout is supported by verified image/factory configuration; no separately authorized direct schema-marker read was available. A single workflow establishes bounded functionality, not scalability, tail latency or repeated cold-start reliability.

Development and cloud testing are now frozen. We retained a compatible rollback image and the authentic review, test and benchmark evidence. The delivered improvement combines lower modeled write work with preserved correctness, measurable trade-offs and a successfully validated AWS workflow. It does not claim reduced AWS billing, actual production-capacity savings or real customer money saved.

**Project/code:** https://github.com/Eshuredd/DryStock

**Evidence:** [review provenance](public-evidence/review-provenance.json), [all local benchmark cohorts](public-evidence/benchmark-summary.csv), [regression results](public-evidence/regression-results.json), [live functional results](public-evidence/live-functional-results.json), [reproduction and limitations](public-evidence/reproduction.md).

Publishing note: replace these relative evidence links with their approved public URLs. This local article is ready for owner review; it has not been externally published.
