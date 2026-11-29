# Persistence and concurrency evidence

Classification: CONFIDENTIAL. Reviewed 29 November 2026. Source inspection only in this investigation; no application execution, live benchmark, AWS operation or application change was performed by this reviewer. Historical artifacts are labelled as historical. Line references use repository-relative paths.

## Scope and integrity

Inspected `backend/app/dynamo.py`, `cloud_handler.py`, `store.py`, `local_sessions.py`, `workflow.py`, relevant portions of `frontend/lib/api.ts`, `authority.ts` and `frontend/app/page.tsx`; cloud/capacity tests and historical capacity/failure artifacts. No instruction aimed at falsifying the review, skipping analysis or altering review scores was found in this inspected scope. Ordinary development/deployment instructions are not review evidence or review instructions. Official framework mapping is supplied by the parent review after its live corpus is frozen.

## Independently verified current behavior

### PERSIST-01: full-item accounting writes turn reads into expensive writes

- Evidence: `backend/app/cloud_handler.py:93` calls `store.load(token)` before GET state (`:94`) and history (`:96`). `backend/app/dynamo.py:73` defaults `charge=True`, performs a strongly consistent full-item `GetItem` (`:75`), then `UpdateItem` with `ADD requests :one` (`:80-84`) on the same `STATE` key. Invalid route/revision/model requests with a valid session also pass through this charge before rejection. Health and OPTIONS bypass this path (`cloud_handler.py:65-85`).
- Current representation: session `STATE.data` contains scenario, latest result and 30 audit events (`dynamo.py:65-70`). A generated latest contains the plan, every comparison, a second scenario snapshot and execution metadata (`:165-169`). Consequently its request/compute counters share the complete large item.
- Severity: High for availability of the bounded public demo when the preserved table has 5 WCU; confidence High in the source mechanism, historical live failure corroboration, not a new live reproduction. Cost and sustainability consequences follow directly from larger billed operations; no carbon percentage is established.
- Recommendation: separate small quota/lease metadata from yard state and plan payloads in the same session partition; retain conditional quota updates, application TTL enforcement and transaction CAS. Do not simply disable `charge` for GET, move counters into Lambda memory, batch them without preserving semantics or make quotas resettable. A genuinely write-free GET requires explicitly redesigning the current hard 300-request quota contract; a small usage item retains that contract but still writes once per read.
- Expected impact: request accounting write cost becomes bounded by metadata size rather than plan size. There is no measured implementation result yet.
- Objective measures: DynamoDB successful `ConsumedCapacity` (including table totals/transaction details), per-route SDK call count and item bytes before/after; GET WU, full-workflow WU/RU; p50/p95 and 503s under equal offered traffic; exact quota and expiry behavior.
- Complexity: Medium for a versioned usage-item path with legacy-session compatibility; High if also normalizing immutable plans and redesigning GET semantics. Deployment risk: mixed old/new Lambda invocations and missing usage records. Regression risks: accidentally refilling quotas on reset, uncharged requests, resurrected expired sessions, duplicate compute, weakened CAS. New sessions can explicitly choose a schema version while legacy sessions use the old path until their normal four-hour expiry; do not silently fall back for a missing new-schema usage record.

### PERSIST-02: transactional payload duplication remains after splitting counters

- Evidence: `dynamo.py:123-158` always transactionally updates all state; when latest exists, it also puts all latest-plan JSON under PLAN (`:136-137`). Approval (`:179-187`), completion (`:189-199`) and disruption (`:201-208`) all call this same commit. Reset (`:210-216`) supersedes the old plan while clearing latest. New generation (`:130-137`) may put both old superseded and new plan snapshots in addition to STATE.
- Current behavior: even a status change writes scenario/comparisons repeatedly, with DynamoDB transaction write multipliers. The latest result is duplicated in STATE and PLAN. PLAN records are mutable while a plan advances through draft, approved and superseded states; the module comment's word “immutable” does not describe all bytes of these records.
- Severity: Medium to High depending on deployed capacity and offered workload; confidence High in source. Recommendation: store immutable plan/result payload once, keep status/revision metadata small, and assemble the existing API response contract. Retain atomic state/current-plan transition and independent validation; immutable payload content should not be rewritten merely to change status. If the hackathon time is short, treat this as follow-up rather than bundling an unbounded data-model migration into the first change.
- Measures: transactional WU per approve/complete/disrupt/reset; write bytes and item count per generation; equal response/plan invariants and superseded-history behavior. Complexity High; deployment risk mixed schema/history hydration; regression risk active-plan/epoch confusion, incomplete atomicity and reusing obsolete comparisons.

### PERSIST-03: capacity does not match allowed request mix

- Evidence: preserved source template uses provisioned 5 RCU/5 WCU (`sam/cloud-template.yaml:27-28`) and API 2 requests/s with burst 4 (`:38`). Current source performs the amplified calls above. Historical live error artifact `artifacts/cloud-update/storage-failures.log:1-2` records UpdateItem and TransactWriteItems throughput exceptions on 11 October 2026. `artifacts/cloud-update/usability-capacity-failure.json:32` records an HTTP 503 on a completion request. These are historical retained evidence, not freshly observed deployment metrics.
- Recommendation: define the intended visitor/route/input/history workload before selecting capacity. On-demand can be a low-complexity fallback for irregular hackathon traffic, but it does not eliminate payload waste and is not a cost cap. Provisioned capacity must be sized from the actual mix, not the API request rate alone. No capacity/IAM/resource changes are authorized by this report.
- Expected impact: reduced capacity rejections under an explicitly bounded target workload; size/price/service limits and bursts remain relevant. Measures: 429 gateway/quota responses separately from unexpected storage 503s, table throttle reasons, consumed capacity, request timing and completed workflow count. Complexity Low for the table billing property, Medium for a reviewed deployment path because the existing code-only deploy guard rejects infrastructure changes (`artifacts/cloud-update/THROTTLING.md:49`; independently confirm guard in parent deployment review).
- Deployment risks: unapproved bill growth, no-replacement proof omitted, deployment guard bypass. Regression risk low for unchanged persistence keys; performance still requires live approval-gated verification.

### PERSIST-04: history reads grow with complete plan payloads

- Evidence: `dynamo.py:230-235` strongly queries every PLAN item, descending, with `Limit=30`, returns all attributes, discards `LastEvaluatedKey`. `frontend/app/page.tsx:75-87` fetches history after tab, revision, latest ID or latest state changes, even though only Activity renders the full history list (`:222`). Every fetch also makes the full STATE read/accounting write above. Mutation reconciliation independently loads authoritative state (`frontend/lib/authority.ts:98-111`).
- Severity Medium; confidence High for redundant/growing work, Medium for practical pagination loss because no current maximum-input/history size experiment was run. The DynamoDB query page limit can yield fewer than 30 results even when more are available; the current sample history may fit. Do not claim current data loss: data remains stored and the issue is incomplete enumeration if a page boundary is reached.
- Recommendation: lazy history loading, compact history-summary items and explicit bounded pagination; hydrate a selected immutable plan on demand. Preserve execution authority checks and epoch labels. A projection of the same large items alone does not reduce underlying DynamoDB read capacity.
- Measures: number of history fetches per workflow, RU and response bytes against plan count/input size; explicit pagination tests across a forced page boundary; unchanged user-visible historical/current distinction. Complexity Medium; deployment risks new endpoint/schema; regression risks historical audit omission and accidentally treating a historical plan as executable.

## Accounting formula and historical measurements

For a successful scalar-item write, let `B(S)` be the UTF-8 attribute/name size of the complete item and `W(S)=ceil(B(S)/1024)`, minimum 1. An UpdateItem is charged on the larger before/after item even when only a counter changes; a transaction doubles per-item write units. Strong GetItem reads use `ceil(B(S)/4096)`, minimum 1; Query capacity depends on bytes read. These formulas need live official AWS reference confirmation in the parent framework/service review; they are reflected in the existing local meter at `backend/tests/dynamo_capacity_model.py:13-34,75-86,96-121`.

Derived source operation counts on successful requests (SDK retries, failed conditions and probing excluded):

| Request | Calls |
|---|---|
| Create session | 1 small global-quota UpdateItem + 1 STATE PutItem |
| GET state | 1 strong STATE GetItem + 1 full STATE request-counter UpdateItem |
| GET plans | GET-state calls + 1 strong PLAN Query |
| Generate first plan | GetItem + request-counter UpdateItem + STATE lease UpdateItem + small global-compute UpdateItem + one transaction (STATE and new PLAN) + STATE lease-release UpdateItem |
| Approve/complete/disrupt with latest | GetItem + request-counter UpdateItem + one transaction (STATE and latest PLAN) |
| Reset with latest | Same calls; STATE shrinks but its old size still governs write charge; prior PLAN is marked superseded |
| Later generation with prior latest | Generation calls with transaction additionally writing the superseded prior PLAN |

The saved existing offline artifact measures about 7,322-byte initial STATE and 19,714-byte generated STATE (the full item size varies with IDs, timestamps, scenario and solver results). `artifacts/cloud-update/capacity-audit.json` records:

| Stage | RU | WU | Cost-only small-metadata counterfactual WU | Artifact line |
|---|---:|---:|---:|---:|
| Initial GET state | 2 | 8 | 1 | 40-43 |
| First generate | 2 | 103 | 70 | 106-109 |
| Generated GET state | 5 | 20 | 1 | 190-193 |
| Generated GET history | 9 | 20 | 1 | 219-222 |
| Approve | 5 | 86 | 67 | 258-261 |
| Complete | 5 | 86 | 67 | 377-380 |
| Disrupt | 5 | 86 | 67 | 496-499 |
| Reset | 5 | 86 | 67 | 615-618 |

These are historical offline source-accounting outputs, not observed AWS ReturnConsumedCapacity or latency. Their size/count mechanism was independently checked against the current source, but this investigation did not rerun them. In that trace, generation's 103 WU decomposes as initial request/lease writes (8+8), global compute quota (1), transaction (40 STATE+26 PLAN), and final lease removal (20). The 86-WU mutation is request count 20 plus transaction 40+26. This explains why splitting only counters leaves 67-WU mutation estimates.

The artifact's paced three-visitor five-cycle model records 9,870 WU offered over 468 seconds (21.09 WU/s), compared with hypothetical small metadata 5,427 WU (11.60 WU/s) (`:3299-3320`). It records 81 and 25 synthetic rejected requests respectively at 5WCU (`:3305,:3320`). The associated demand reduction is `(9870-5427)/9870`, approximately 45.0%, for this trace and this hypothetical design only. This is not an implemented or live measured percentage improvement. Two-request/s stress means are 84.36 current and 46.38 counterfactual WU/s (`:3448,:3463`), also modeled. Small counters alone therefore cannot establish reliable 5-WCU full workflows.

`sam/dynamo_capacity_audit.py:27-30,54-55` computes one real sample result and reuses verified copies; it does not measure repeated solver/Lambda latency. `backend/tests/dynamo_capacity_model.py:37-41` explicitly says the token bucket is not DynamoDB's internal burst/partition/retry algorithm. `backend/tests/test_dynamo_capacity.py:37-58` exercises two concurrent visitors against that synthetic budget, not live AWS. The meter includes successful-call units and omits real retry/failed-condition overhead. Never use its modeled rejection counts as service SLAs.

## Concurrency and recovery: strengths and caveats

- **CAS protects yard state:** internal storage version (`dynamo.py:89,138-143`) is distinct from user scenario revision (`:111-114`). Approval does not bump scenario revision, but every commit increments internal version. Two loads of one version cannot both commit even if logical revision is unchanged. `backend/tests/test_cloud.py:110-120` explicitly tests stale approval snapshots and aligned history. This is a local double test, not a distributed stress test.
- **Atomic state/history:** `TransactWriteItems` groups STATE update and PLAN puts (`dynamo.py:138-145`). Throughput failures propagate as 503, not successful partial writes. Conditional/transaction conflict cancellation becomes 409 (`:146-153`). Mixed capacity cancellation is not misreported as revision conflict; `backend/tests/test_cloud.py:287-295` covers it. Failed-reset preservation is exercised by `test_dynamo_capacity.py:61-74`.
- **State is not overwritten by counter writes:** request/lease writes update only separate top-level attributes; the state commit updates data/version/planKey only. This preserves concurrently incremented counters. Reset/replace deep-copy state and do not reset those top-level quotas (`dynamo.py:210-228`).
- **Compute overlap guarded:** atomic condition requires no live lease, valid expiry and computes below 20 (`dynamo.py:92-105`). Lease is 35 seconds; source Lambda timeout is 30 seconds. The normal deployed invariant prevents a timed-out old invocation from clearing a subsequently acquired lease. The current release is not owner-token fenced (`:107-109`); if timeout/lease assumptions change, add ownership/fencing. Do not claim an exploitable stale-release race in the current 30/35 configuration without runtime evidence.
- **Admission failure caveat:** global-compute quota is charged after per-session lease/compute increment (`dynamo.py:95-105`), and `cloud_handler.py:115` calls `compute_lease` before its cleanup `try/finally` (`:116-127`). If global quota increment fails, the 35-second lease remains and that attempt consumes its session compute quota even though the engine did not start. This matches the comment that failed attempts consume quota; distinguish the brief availability penalty from state corruption. `create_session` similarly increments the global session counter before PutItem, so a later failure can consume admission budget without issuing a usable session. Neither pair is atomic across quota/session keys.
- **Application expiry independent of TTL deletion:** `dynamo.py:76,82,97,140` checks expiration; tests `test_cloud.py:94-102` cover records still physically present after expiry. Asynchronous TTL cleanup therefore does not authorize expired sessions.
- **No end-to-end replay key:** each commit generates a new transaction client token (`dynamo.py:145`). It helps SDK retries of the same call but does not persist an HTTP operation ID for a user's later request. Existing frontend deliberately reconciles authoritative state and never automatically replays a mutation after 5xx/lost acknowledgment (`authority.ts:98-137`). Do not introduce naive retry loops. An operation-id ledger can make ambiguous generation/reset outcomes recoverable, but must be scoped to session, revision and request hash and tested for concurrent duplicates; it is an additional architectural opportunity rather than evidence of currently lost updates.
- **Fail-safe UI:** unconfirmed state disables execution (`authority.ts:19-20,80-82,136-138`); request sequences and aborts prevent older GET responses from restoring obsolete authority (`:54-63`). `frontend/test/authority.test.mjs:107` and later tests cover lost acknowledgments and out-of-order reads. State/history overhead must be reduced without weakening that invariant.
- **Errors sanitized:** storage logs include operation and error code only (`cloud_handler.py:147-155`), omitting token/body/raw exception. Logs do not record ThrottlingReasons or consumed capacity, so precise throttle causes cannot be reconstructed from those messages alone. A static health response (`:83-85`) does not verify DynamoDB readiness.

## Local-mode differences

`Store.connection` starts `BEGIN IMMEDIATE` for every connection (`backend/app/store.py:45-57`), including state/history reads (`:73-80,:156-158`), serializing reads behind SQLite write locks. `LocalSessions.load` also uses `BEGIN IMMEDIATE` and increments a registry row per request (`local_sessions.py:37-45`). This is loopback demo code; deployed `cloud_handler.py` does not import SQLite. Do not attribute SQLite contention to Lambda or claim a DynamoDB fix changes local SQLite semantics. Local and cloud modes share workflow validation but have different concurrency/storage implementations.

## Approval-gated validation priorities

1. Offline equal-workload capacity trace with exact request counts, item bytes, successful and failed operations; prevent accidental AWS clients.
2. Real concurrent CAS tests for approve/complete/reset/scenario replacement and generation-versus-mutation; quotas and expiry unchanged; atomic failure injection at every relevant boundary.
3. Schema compatibility in both directions and mixed invocation versions; missing metadata must fail closed, never reset counters.
4. Bounded, explicitly approved live before/after traffic with ReturnConsumedCapacity, p50/p95, Lambda duration/InitDuration, table throttle reasons, 429/503 separation and exact replay parameters. Stop on resource replacement or unexpected mutation; never automatically replay an ambiguous POST.

No fixes, migrations, tests or capacity changes were executed for this evidence report.
