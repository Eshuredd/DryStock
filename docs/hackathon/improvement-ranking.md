# DryStock hackathon improvement ranking
CONFIDENTIAL — November 29, 2026. Primary local implementation and benchmarks approved/completed. Deployment, IAM, cloud benchmarking and commits remain unapproved.

## Final implementation checkpoint

Keep persistence optimization as the primary recommendation. The bounded extension now separates META and immutable RESULT/PLAN metadata while retaining mutable scenario/events in STATE. It passes184backend and50frontend tests and shows72.03%fewer modeled WU in the sample workflow, with identical API outcomes. Small-custom RU rises16.67%, calls increase28.1%and all local timing cohorts are slower; no live improvement is claimed. Full scenario/audit normalization is deferred. Current health/read-access/image validation blockers are release gates, not reasons to expand scope. [Results](implementation-results.md), [benchmark trade-offs](benchmark-results.md), [readiness](deployment-readiness.md).

The final five opportunities and their relative order remain below. Primary complexity/feasibility estimates now refer to the delivered bounded slice plus outstanding release work; other scores remain reviewer judgments. Fallback on-demand capacity is still unapproved and does not repair unresolved health or denied inspection. Do not switch to it automatically.

## Recommendation
**Primary: redesign DynamoDB persistence so quota/lease and lifecycle writes operate on small items, while large optimization results are stored once.** Keep revision compare-and-swap (CAS), atomic state/current-plan transitions, capability isolation, expiry enforcement and authoritative UI reconciliation. Measure write units per identical workflow, not just request latency.

**Fallback: change the existing session table's capacity mode to on-demand after explicit infrastructure approval and a no-replacement change-set review.** This addresses fixed provisioned throughput pressure, not write amplification. It is not a spending cap or a guarantee of zero throttling. If cloud baseline/read authorization remains unavailable, neither option has a validated live before/after yet.

The official rules favor one correct, demonstrated recommendation. Engineering complexity is not an official judging criterion. Rankings below are reviewer estimates, not AWS judging predictions, benchmark outcomes or promised gains. See [official requirements](evidence/hackathon-rules.md) and [official skill invocation](evidence/official-skill-use.md).

## Scores (1–10)
Higher is stronger except **complexity**, where higher means harder. Measurable impact scores the strength of a provable result, not an invented improvement percentage. Decision index = mean of innovation, usefulness, measurable impact, demo, judging alignment and feasibility; complexity is shown separately as execution risk. Equal indexes favor feasibility/correctness within the deadline.

| Rank | Verified opportunity | Innovation | Complexity | Usefulness | Measurable impact | Demo | Judging alignment | Feasibility | Decision index |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Small control records + immutable result payloads (bounded slice) | 8 | 6 | 9 | 10 | 9 | 9 | 8 | 8.83 |
| 2 | Lazy history loading + bounded summaries/pagination | 7 | 4 | 8 | 9 | 8 | 8 | 9 | 8.17 |
| 3 | Recover ambiguous commands with persistent operation IDs; atomic admission | 8 | 7 | 9 | 8 | 9 | 9 | 6 | 8.17 |
| 4 | Match table capacity mode to irregular admitted traffic — fallback | 4 | 2 | 9 | 9 | 8 | 7 | 9 | 7.67 |
| 5 | Validate whole release before mutation; health-gated rollback | 7 | 6 | 8 | 8 | 8 | 8 | 7 | 7.67 |

Feasibility assumes an experienced owner, prompt approval, accessible existing deployment path and a recovered API. At initial review start roughly32 hours remained to the earlier Terms deadline. Estimates are planning judgments; recompute remaining time before choosing. **Use December 1,2026 02:30IST**, corresponding to November 30 13:00PST in the Terms, despite the later event-header time. Reserve at least4 hours for evidence, video, public links and submission.

## 1. Persistence redesign — primary
**Verified basis:** `backend/app/cloud_handler.py:93` charges every authenticated read through `DynamoStore.load`; `backend/app/dynamo.py:75-84` strongly reads STATE then updates its counter; `:95-109` writes lease attributes on the same large item; `:123-158` transactionally rewrites STATE and plan snapshots for lifecycle changes. AWS charges UpdateItem on full before/after item size, even for one attribute ([AWS read/write accounting](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html)). This connects Reliability, Performance, Cost and Sustainability in a single visible change.

**Baseline:** operation counts, full item bytes, actual consumed read/write units by route and lifecycle stage, cold/warm duration, p50/p95/errors and correct completed workflows. Existing offline trace reports generated GET20 WU, generate103 WU, approval/completion86 WU; those are historical model outputs, not fresh AWS measurements. Small counters alone left a modeled11.60 WU/s under the old paced mix, still above5 WCU. No claim that counters alone solve all throttling.

**Required changes:** bounded META quotas/lease, small versioned state/control record, separately stored scenario and immutable result payload, small plan-status/history records, response hydration that preserves API authority, atomic pointer/status updates and expiry. Use one existing table and no new IAM scope if possible. Do not drop transactions or put mutable approval state into a cache. Detailed design and compatibility gates are in [implementation plan](implementation-plan.md).

**Proof/demo:** identical seeded workflow and deployment settings before/after; expand STATE/result sizes while showing the quota counter's item size and write charge remain bounded. Approve/complete the same valid schedule; race a stale approval against a state change and show exactly one valid transition, with no partial state/history commit. Show fewer measured WU per successful workflow alongside identical validator results. Report increased read/hydration cost if any. A signed-off offline model proves mechanism; approved live ReturnConsumedCapacity plus CloudWatch confirms AWS impact.

**Competitiveness:** substantive data-model engineering with easy-to-read evidence. Biggest risk is schema/transaction regression. Spend the first approved4 hours validating compatibility and a narrow vertical slice; switch to fallback if a correct deployable slice plus proof cannot fit. Full normalization may need16–24 engineering hours plus release/demo time; small counters alone may need6–10 hours but support only a narrower claim.

## 2. Lazy, bounded history
**Verified basis:** `frontend/app/page.tsx:75-87` fetches complete history on tab/revision/latest changes; `backend/app/dynamo.py:230-235` strongly queries full PLAN records and ignores continuation. A projection on existing large records alone will not reduce DynamoDB read units.

**Baseline:** history calls, bytes and RU per ordinary generate/approve/complete workflow, plan count, current state size and explicit query-page boundaries. **Changes:** fetch history on Activity demand; cancel stale requests, invalidate after relevant operations; optional compact summary records/cursor pagination and selected-plan detail hydration. Keep `authority.ts` reconciliation unchanged.

**Proof/demo:** ordinary planner tabs make no history requests, Activity still shows the correct newest plan and previous epochs; a forced multi-page test retrieves all expected records without permitting historical execution. Compare network waterfall and total RU/WU at equal workflow success. Expected effort4–8 hours for lazy loading; summary schema/pagination may take8–12. Narrow frontend-only version is safer but less architectural.

## 3. Reliable command recovery/admission
**Verified basis:** `dynamo.py:145` creates a fresh transaction token per commit, not an HTTP replay identity. `cloud_handler.py:115-116` acquires admission before the cleanup block; `dynamo.py:95-105` charges session lease before global quota. Existing UI correctly refuses automatic POST replay (`frontend/lib/authority.ts:98-137`); no lost-update corruption demonstrated.

**Baseline:** lost-acknowledgment outcomes, concurrent duplicate requests, quota charges per accepted/rejected command and lease recovery time. **Changes:** session-scoped operation ID + canonical request hash and revision/epoch binding; atomically persist outcome with command transition; reject key reuse with different payload; make admission failure cleanup/charging semantics explicit. It must not bypass validation, TTL, quotas or CAS.

**Proof/demo:** interrupt acknowledgment after a committed command, submit the same ID again, receive the same outcome without a second plan or charge; concurrently duplicate it; inject a failed admission and show the intended bounded recovery. This is compelling reliability engineering, but persistent replay contracts and expiry are larger risks than lazy history. Estimate12–20 hours; do not bundle it into the primary data-model fix before the deadline.

## 4. Capacity alignment — fallback
**Verified basis:** source5 RCU/5 WCU versus API2rps/burst4 and amplified operations; historical October logs record storage throughput exceptions. Current live billing/capacity is unverified because reads were denied. **Baseline:** recover health first; confirm live table configuration; measure approved equal offered workload, consumed capacity, throttle reasons, unexpected503 s versus intended429 s, latency and successful workflows.

**Changes:** reviewed in-place billing-mode update; preserve primary keys, table physical identity, TTL, encryption, IAM and application semantics; prepare a dedicated narrowly allowed infrastructure change because existing deployment guard rejects configuration changes. Confirm current mode-change limits and regional prices at implementation time. Budget notification/maximum throughput settings require separate explicit review, not silent addition.

**Proof/demo:** same paced multi-visitor workflow and quotas, before/after storage errors and latency; no increase in offered traffic to manufacture results. Explain unchanged WU per operation and new usage-priced cost. Estimated2–4 hours after permissions/health prerequisites. Less innovative than eliminating wasted work, but correctness and a real measurable outcome can still be competitive.

## 5. Safe release and recovery
**Verified basis:** `sam/Deploy-Cloud.ps1:144-147` executes backend change before frontend validation/build at`:161-166`; source uses unaliased `$LATEST`. Existing no-replacement and permission-change guards are strengths.

**Baseline:** failure position in deployment process, current recovery steps/time and mixed frontend/backend compatibility. **Changes:** build/test all artifacts before mutation; immutable release manifest/digests; backward-compatible rollout, retained previous artifacts and tested health-triggered rollback. Alias/canary changes are optional infrastructure work requiring separate review, not an assumed free addition.

**Proof/demo:** a deliberately failing local frontend build stops before any cloud write; an isolated approved bad-release exercise returns to known-good behavior with evidence. No destructive release demonstration on the public demo. Estimate8–16 hours. Strong Craft & Execution story; larger rollout/permission scope makes it a secondary option here.

## Not selected without additional evidence
- Lambda memory reduction: two historical warm samples and a memory high-water mark do not prove correct sizing under max input.
- Lazy OR-Tools import: eager import is verified, but cold-start penalty has not been measured. Keep as hypothesis.
- Replacing the optimizer/adding an agent: existing CP-SAT, baselines and independent validation are already substantive; this would distract from the review-derived recommendation.
- Cross-Region DR: prohibited for this project and unnecessary for the stated fictional temporary demo.
- Observability: essential enabling work for the chosen fix; a dashboard alone lacks proven improvement until a defect is acted on.

## Submission story
"Our agent found that a page read was metered by writing the whole planning result. We separated changing control data from unchanged results, kept atomic safety, and measured the same user workflow before and after." Use only actual achieved results after approval. Show official skill provenance, exact reviewed source lines, failing baseline, focused diff, validator/concurrency checks and measured outcome within180 seconds. Publication itself is not authorized by this investigation.
