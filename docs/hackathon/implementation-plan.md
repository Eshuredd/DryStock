# Implementation plan — approved local scope completed
CONFIDENTIAL. November 29, 2026. Local code, tests and non-costly benchmarks were approved and completed. **Deployment, IAM changes, cloud benchmarks and commits remain unapproved.**

## Final checkpoint decision and protocol

The authoritative implementation is the bounded control split plus immutable RESULT extension described in [implementation results](implementation-results.md). The earlier full-normalization proposal below is retained as historical design context, not a description of the delivered schema.

1. Preserved commit `fbdaa3825426b9a8ce4b941c8a0ea4e66dff1adc`, working tree, original source, official review archive/hashes, 118 backend and 50 frontend passing baseline tests, and a pre-edit local capacity trace.
2. Separated quota/lease counters into META for newly created v2 sessions; retained in-place legacy read/write support. Control-only checkpoint:143 passing backend cases.
3. Extended to immutable RESULT records and small PLAN lifecycle metadata in the same session/table. STATE retains the mutable scenario, metadata and newest30events. Separate SCENARIO/HEAD/AUDIT normalization was deferred to reduce migration and consistency risk.
4. Atomic creation publishes STATE+META. Every mutation transaction CAS-updates STATE and the matching META.stateVersion; generation conditionally creates RESULT and fences any handler-owned lease; status/history updates remain in the same transaction. A failed publication creates no visible payload/history. No transactions were dropped.
5. Strongly read STATE + referenced immutable RESULT forms one coherent snapshot; no extra version loop is needed because scenario/status/event metadata live in that STATE snapshot and RESULT never changes. Missing META or RESULT fails closed. Full history is hydrated to preserve API contracts; request-local reuse applies only to immutable payloads.
6. Used existing underlying GetItem/PutItem/UpdateItem/Query IAM actions. A standalone ConditionCheck experiment was replaced with a conditional META version update, avoiding a new ConditionCheckItem permission while retaining integrity checks. Live runtime grants remain unverified.
7. Completed final184-pass backend suite (13v2-only skips on legacy),50frontend tests, typecheck/lint/frontend production build, and six matched local before/after cohorts. See [benchmark results](benchmark-results.md), including slower local timings and read/call overhead.

The only remaining execution plan is release preparation after explicit approval: inspect healthy live infrastructure through an approved read path, validate the Python3.12 image, prepare a v1-creating/v2-capable rollback image, review an unchanged-resource code-only release, and perform separately approved bounded live correctness/capacity checks. [Deployment readiness](deployment-readiness.md) defines these gates and exact diagnostic permissions. No AWS mutation is authorized by this document.

Creation flag: `DRYSTOCK_SESSION_SCHEMA=1` creates v1 while understanding both formats; default2creates v2. It does not migrate existing sessions. Do not send v2 sessions to the original binary. Legacy sessions retain ordinary four-hour expiry and their counters. Freeze feature scope now; retain the final four hours before December1,2026 02:30IST for submission.

## Original reviewed proposal — historical context

## Decision and prerequisites
Choose small DynamoDB control records plus separately stored immutable optimization payloads as the primary architectural improvement. The acceptance claim is reduced measured storage work for an equivalent correct workflow. It is **not** zero writes on GET, guaranteed5 WCU reliability, a predetermined speedup or measured carbon reduction.

Before implementation/release: confirm participant eligibility and the earlier submission deadline; confirm current project plan/spend status and selected Region through AWS Settings; recover a healthy API and obtain an approved way to inspect current deployment/metrics. Existing dry-stock MCP authentication succeeded but resource reads were denied. Do not work around denial by switching credentials or broadening IAM. The observed health error is unrelated to any proven diagnosis; source health returns before DynamoDB access.

## Preserve these invariants
1. Bearer token stays256 random bits; only hashed session keys persist; no token/body in logs or artifacts; no cross-session reads or writes.
2. Four-hour application expiry is enforced on every admission/commit; TTL deletion is asynchronous and never grants access. Missing or expired metadata fails closed; do not recreate it with UpdateItem upserts.
3. The300 request/session,20 compute/session,100new-session/hour and200 compute/day limits retain their existing meanings; reset/scenario replacement never replenish quotas. Rejected/failed-attempt charging remains explicit and tested.
4. Internal storage version is distinct from business scenario revision. CAS is required for every state-changing transition, including approval when business revision stays unchanged.
5. HEAD/current-plan/status/history/audit transitions remain atomic. Payload publication must never expose a plan whose state transition failed.
6. Thirty-second Lambda timeout and35 second lease relationship remains unless independently reviewed. Add a lease owner token/fence if admission or timeout structure changes; only the owning invocation can clear its lease.
7. Independent output validation, scenario validation, active-plan identity, approved status, completion checks and epoch boundaries remain authoritative. Historical plans never become executable through hydration.
8. Frontend authoritative reconciliation and stale-response cancellation remain. No automatic replay of ambiguous POSTs. A faster GET must not re-enable stale execution.

## Proposed same-table layout
Names below are illustrative key prefixes, not deployed resources. No new tables/indexes/services or IAM expansion are part of this primary scope.

| Record | Contents and size goal | Changed when |
|---|---|---|
| META | expiresAt, schema, requests, computes, leaseUntil, leaseOwner; <=1 KiB including attribute names and keys | Authenticated request/compute admission/release |
| HEAD | Internal version, business revision, epoch, input-source, immutable scenario/result pointers, current plan ID/status; bounded control metadata | Successful workflow transition |
| SCENARIO#revision/version | Full immutable scenario version; original plan input remains distinguishable from current completed/disrupted scenario | Input replacement, disruption, completion, reset |
| RESULT#planId | Full validated plan, three baselines, execution metadata and original scenario reference; immutable | New generation only |
| PLANMETA#ordered-id | Compact creation/status/revision/epoch/summary, result pointer | Generation, approval, completion, supersession |
| AUDIT#event-id | Bounded event detail with session expiry; preserve API's newest30event semantics | Successful workflow transition |
| Existing QUOTA records | Shared hourly/daily admission counters | Existing quota path |

Do not put a full scenario, event list or comparison arrays into META/HEAD by convenience. Measure actual key+attribute bytes. Every record gets the same session expiry; immutable or orphan payloads expire without a new cleanup service. Avoid scans and avoid any prefix that permits another session's lookup.

## Read and write protocol
**Session creation:** create v2 metadata/head/initial scenario atomically after existing bounded global admission. Token is returned only after a committed initialization. Any residual shared-quota charge on failed creation remains an explicit existing behavior unless separately approved.

**Authenticated GET:** conditionally increment the small META record, checking existence, expiry and request quota; strongly read HEAD; fetch referenced immutable payloads and status metadata; return the existing API shape. Hydration must represent one coherent version. One option is to read pointer keys, then TransactGet HEAD plus referenced items and confirm the HEAD version/pointers still match; on change discard and retry a small bounded number of times. Another is a strong-read/version-double-check protocol. Choose one based on measured extra read cost. Never mix a new HEAD with an older scenario or approve on an eventually consistent cached pointer.

**Generation:** acquire the per-session compute lease on META under the same expiry/quota conditions; retain global daily compute admission. Validate solver output. Persist immutable RESULT under a unique conditional key, then transactionally CAS HEAD and create/update small PLANMETA and AUDIT records. An unreferenced result after a failed transaction is harmless and expires; do not list RESULT records directly as visible history. Verify any ambiguous pre-write before retrying. Release only the owned lease in cleanup. Atomic result+metadata publication in one transaction is also valid but costs transactional units for the large payload; benchmark both before choosing. Scope excludes a new HTTP idempotency contract.

**Approval/completion/disruption/reset:** continue using shared workflow functions and validation. Transactionally compare prior HEAD version and expiry, update current controls/status/history/audit, and write a new scenario snapshot only when scenario content changes. Do not rewrite RESULT for a status change. Supersede the previous plan atomically when clearing/replacing current plan. A commit conflict returns409 without a partial transition; throughput/unknown failures retain safe503handling. Preserve cancellation-reason distinctions.

**History:** read PLANMETA summaries with a bounded page/cursor contract; hydrate original detail when required. Avoid frontend history work on unrelated tabs. If API shape remains full history for compatibility, account for the additional hydration cost and cap pages explicitly. ProjectionExpression on existing large PLAN records does not itself reduce read capacity. Keep selected-plan details/current authority separate.

## Compatibility, rollout and rollback
- Limit v2 creation to newly issued sessions initially. Keep a legacy reader/writer for existing v1 sessions until their ordinary expiry. Do not scan, reset or migrate strangers' sessions.
- A failed v2 lookup must never fall back to fresh counters or reset compute allowance. Schema marker and required item presence are validated together.
- **Rollback compatibility is a release gate.** Today's old image cannot be assumed to read v2. First prepare a compatibility release that understands v1 and v2 but creates v1, retain it as the rollback image, then enable v2 creation in the candidate. Alternatively prove a single-release compatible rollback design before rollout. Never roll back blindly to the pre-v2 binary after v2 sessions exist.
- Review mixed old/new invocation behavior; allow in-flight requests to drain before changing schema-writing mode. A schema feature flag must not let two code versions reinterpret the same session differently.
- Prebuild/test backend and frontend before any cloud mutation. Retain immutable build artifacts and a known-good frontend. Existing code-only deploy guard still rejects infrastructure changes; do not bypass it.
- Review proposed change set for physical resource preservation, unchanged table keys/TTL/encryption/throttles/IAM and no unintended additions. Same-table application changes do not authorize resource creation.
- Keep current memory, timeout, gateway rate limits and table capacity constant for the primary A/B measurement; capacity-mode changes belong to a separate experiment.

## Approved-work sequence and decision gates
Effort ranges are estimates, not commitments. Clock starts only after explicit approval and prerequisite access/health recovery. Target completion at least4 hours before the earlier Terms deadline.

| Stage | Work | Acceptance gate | Estimated effort |
|---|---|---|---|
| 0 | Freeze baseline source/build/config and exact workload trace; select claims | Healthy API; inspectable config; immutable before evidence; explicit traffic/cost allowance | 1–2 h |
| 1 | Implement v2 META + coherent HEAD hydration and dual-schema contract | Same responses, quota/expiry/CAS tests pass; missing META fails closed | 3–5 h |
| 2 | Separate RESULT and status writes; preserve atomic history/epoch | No partial state/history or stale execution under injected failures/races | 5–8 h |
| 3 | Representative offline accounting + real concurrency/contract tests | Lower work at matched workload; no reliability regressions; explain trade-offs | 2–3 h |
| 4 | Compatibility image/change-set review, then separately approved release and bounded live A/B | No replacement/IAM drift; live capacity/latency/correctness proof | 2–4 h |
| 5 | Curated write-up, <=180 s video and public links; submit | All qualification items present and public; deadline met | 3–4 h |

**Go/no-go after the first4approved engineering hours:** proceed only if a coherent dual-schema vertical slice, known-good rollback path and baseline instrumentation are credible. If not, choose the fallback and preserve correctness. A META-only result may be submitted as a smaller improvement only with narrower measured claims; do not label it full persistence normalization or claim it solves all 5 WCU workflows.

## Necessary regression checks (after approval)
- Existing backend/frontend/deployment guard suites; independent validator and baseline objective equality; sample and disrupted scenarios; maximum valid custom input.
- Boundary300/20 requests/computes and expiry with physically present TTL-expired items; simultaneous final allowed admissions; reset/replace preserve counts.
- Same-version approval versus approval, completion versus completion, generation versus disruption/reset; one appropriate winner, conflict for stale state; no silent overwrites.
- Lease cleanup after success/failure/timeout, wrong-owner release rejected; global quota failure before/after lease charge; session creation partial failures.
- Inject failure before payload write, after payload write/before transaction, after commit/before response, during cleanup and during hydration. Orphans invisible; committed outcomes recovered by authoritative read.
- Legacy/v2 and mixed-version contracts; rollback-image v2read support; historical epoch/status preserved; explicit query pagination boundary; missing records fail closed.
- Frontend no POST replay, lost acknowledgment, out-of-order reads, uncertain-state execution disabled, unmounted/session-switched requests cannot restore authority.

## Fallback implementation scope
If separately selected/approved: verify current table mode; prepare a narrowly reviewed in-place on-demand billing change; preserve resources and all semantics; review cost/current mode-change restrictions. Use a dedicated infrastructure review path rather than editing away code-only deployment safeguards. Benchmark identical offered workload and distinguish lower unexpected errors from unchanged units per request. Rollback to provisioned capacity requires current demand sizing and mode-change constraints, so it is not an immediate unrestricted toggle. No fallback changes were performed.
