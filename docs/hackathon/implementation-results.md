# DynamoDB persistence implementation results

November 29, 2026. Local implementation and tests are complete. The owner subsequently committed and pushed the implementation/evidence as `618b3e2`; subsequent backend image deployments are recorded below; no further commit/push was performed. **No IAM, infrastructure, billing mode or capacity was changed.** Current image/runtime/health verification is in [deployment readiness](deployment-readiness.md), and public-evidence exposure is documented in [the artifact audit](public-artifact-review.md).

## Final delivered AWS checkpoint — development frozen

The approved candidate deployed with all nine identities/settings unchanged and passed one actual live v2 generation/approval/task-completion workflow plus legacy continuation/isolation. Independent plan and all three baselines validated; state/history reconciled exactly. Final phase observed no HTTP errors/throttles. First computation was 3.64 seconds API end to end, with solver-reported 1.347 seconds. These are bounded functional observations, not live capacity or cold-start reliability measurements. No source code was modified during release. [Final evidence](final-release-results.md); [submission drafts](submission/checklist.md).

## Corrected candidate published; execution pending

The tested candidate image is now published and its exact image-only change set is verified, without deployment or smoke traffic. Corrected compatibility remains active and retained for rollback. All nine identities/settings remain unchanged; first live candidate computation, fresh v2 workflow and actual capacity savings are unverified. [Candidate preparation evidence](lazy-candidate-release-preparation.md).

## Corrected compatibility deployed; single health response passed

The approved lazy-import compatibility release reached CloudFormation UPDATE_COMPLETE and Lambda Active/Successful with nine unchanged identities/settings. Its one health check returned 200 in 1.48 seconds without retry. Corrected candidate remains unpublished; live first computation and fresh v2 workflow are unverified. No actual consumed-capacity saving or causal AWS initialization improvement is claimed. [Release evidence and next gate](lazy-compat-release-results.md).

## Corrective compatibility artifact prepared

The tested lazy-import compatibility image has been published under explicit owner approval; its strict image-only change set is verified but not executed. Corrected candidate remains local. All existing application/resource identities and runtime settings are unchanged, and no new live API or capacity result is claimed. [Prepared release and retained rollback](lazy-compat-release-preparation.md).

## Narrow local startup correction

Approved lazy solver loading moves only two imports into computation functions. New corrected images passed complete backend suites (188 passed, 13 skipped each) and matched startup/first-computation validation, including v1/v2 persistence without solver imports. Persistence implementation is unchanged. No corrected artifact is published/deployed and no AWS initialization fix or consumed-capacity improvement is established. [Local corrective evidence and gated release plan](lazy-solver-validation.md).

## Latest recovery checkpoint

Compatibility rollback deployed successfully with nine unchanged resource identities, but its single health request also returned 503. Traffic stopped; current healthy service and candidate v2 workflows remain unverified. Historical original-image logs establish a pre-existing initialization issue; identical release filesystem layers and unchanged solver imports argue against attributing it to persistence optimization. A small deferred-import corrective experiment is recommended pending approval; no application fix or extra image was made. [Recovery evidence](rollback-and-initialization-investigation.md).

## November 30 AWS release checkpoint

The compatibility image passed its live legacy workflow in Phase B. Phase C deployed the candidate successfully with all nine resource identities preserved, but its first health request returned HTTP 503. Validation stopped: legacy continuation and fresh v2 behavior were not verified on the candidate. Same-window Lambda logs show an initialization timeout; exact root cause remains unverified. The compatibility rollback image is retained; no manual rollback was executed. [Phase C evidence](release-phase-c.md). Local tests and modeled capacity results below remain valid within their stated scope; they do not establish healthy candidate production behavior or actual AWS capacity savings.

## Delivered behavior

New sessions use the existing table with four record types in the same hashed session partition:

| Record | Contents | Write behavior |
|---|---|---|
| STATE | Current scenario, revision, epoch, newest 30 events, current plan lifecycle metadata, internal version and result pointer | CAS update in each workflow transaction |
| META | Request/compute counters, expiry, schema, matching stateVersion and owned 35-second lease | Conditional admissions; transactional version advance |
| RESULT#planId | Validated plan, three baselines, original scenario and execution metadata | Conditional creation once, atomically with publication |
| PLAN#ordered-version#planId | Creation/epoch, mutable status/revision and result pointer | Atomic history/lifecycle updates, without result rewrites |

Shared QUOTA rows retain their previous semantics. All session records carry the same four-hour expiresAt; application admission and commits enforce expiry independently of asynchronous TTL deletion. APIs still return the original fully hydrated state/history shape. No optimizer or frontend application code changed.

The existing internal CAS version remains separate from the business revision. Every v2 transaction conditionally advances both STATE.version and META.stateVersion. Generation additionally checks the owned, unexpired lease when the handler acquired one. Old owners cannot publish late results or clear a replacement lease. Failed shared compute admission still consumes the existing per-session compute charge, but cleanup now releases only its own lease.

Immutable publication remains **inside** TransactWriteItems. A failed transaction exposes no RESULT, history, supersession, event or current-state change. Current-plan status remains in the mutable snapshot, not in RESULT. Strongly reading STATE then its immutable RESULT produces one coherent snapshot even if another command changes STATE between those reads. History reuses only this request's already-read immutable payload, never mutable authority.

## Checkpoint and scope decision

The control-only checkpoint passed 143 backend cases, including both storage layouts. Its source and test output are preserved under `evidence/implementation-candidate/control-slice-*`.

The checkpoint supported extending the slice to immutable results. Full separate SCENARIO/HEAD/AUDIT normalization was deliberately deferred: it adds migration, pointer consistency and rollback surface without being necessary to prove the selected improvement before the deadline. Mutable scenarios and bounded events remain embedded in STATE and are still rewritten. This is the approved bounded extension, not a claim of complete normalization or constant-sized business transitions.

A standalone META ConditionCheck was evaluated and rejected because it needs an additional IAM action absent from the repository runtime policy reference. The final design uses an atomic conditional META.stateVersion Update, retaining the existing GetItem/PutItem/UpdateItem/Query action set. This costs two modeled WU per transition; it is included in final measurements. Actual deployed runtime policy remains unverified.

## Compatibility and safeguards

- Existing unmarked sessions are read and written as legacy v1, with no migration, scans, counter reset or changed session expiry.
- `DRYSTOCK_SESSION_SCHEMA=1` selects legacy creation only; the same new code still reads and writes existing v2 sessions. Default creation is v2. Invalid flag values fail initialization.
- A v2 session missing META fails closed; it never falls back to legacy counters. Missing immutable results return sanitized unavailability and cannot be approved.
- The existing 300-request, 20-compute, 100-session/hour and 200-compute/day limits retain their meanings. Reset/scenario replacement do not replenish them.
- Business validation, active plan/epoch rules, independent result validation, transaction error distinctions, capability isolation and frontend authoritative reconciliation remain intact.
- The old pre-implementation image is **not** a safe rollback target after v2 sessions exist. Use a tested compatibility image of the new reader with legacy creation, as detailed in deployment readiness.

## Verification

| Check | Result | Evidence |
|---|---|---|
| Pre-edit backend suite | 118 passed | evidence/implementation-baseline/backend-tests.txt |
| Pre-edit frontend suite | 50 passed | evidence/implementation-baseline/frontend-tests.txt |
| Control-only checkpoint | 143 passed | evidence/implementation-candidate/control-slice-tests.txt |
| Final backend suite | 184 passed, 13 skipped | evidence/implementation-candidate/backend-tests.txt |
| Final frontend suite | 50 passed | evidence/implementation-candidate/frontend-tests.txt |
| Typecheck / lint / production frontend build | All passed | Corresponding *-check.json and *-tests.txt files |
| Git whitespace check | Passed | Final local validation |
| Official review archive / root ledger hashes | Verified / unchanged | evidence/implementation-candidate/verification-manifest.json |

All 13 skips select v2-only structural checks out of the legacy fixture, not missing dependencies. Existing cloud contracts are now exercised against both schemas. One existing FastAPI/Starlette test-client deprecation warning remains.

New tests cover same-version concurrent approve/complete/reset/disrupt/generate, generation versus reset, stale revision/version rejection, expired/replaced lease ownership and publication fencing, final request admission, unchanged quota charges, shared quota rejection cleanup, lost commit acknowledgment, actual transaction rollback of new history/results and old supersession, missing controls/results, hydration during a concurrent reset, mixed creation modes, 20-generation quota/history, expiry and large payloads. Existing tests retain isolation, custom scenarios, validator failures and frontend authority/reconciliation coverage.

Moto concurrency tests explicitly serialize the mock's atomic storage operation while releasing two callers holding the same version together. This models the AWS atomicity contract; it does not establish real distributed transaction-conflict, timeout or retry behavior.

## Measured outcome

The sample matched local workflow uses **851 -> 238 modeled WU (72.03% lower)** and **116 -> 109 modeled RU**. Across the matched matrix write reductions range from 54.84% to 88.40%, including explicitly synthetic size cases. Creation costs more, small-custom reads rise 16.67%, API storage calls rise 64 -> 82, and local Moto timings are slower. See [complete results and raw evidence](benchmark-results.md). No live AWS capacity, cost or speed improvement is claimed.

## Source and provenance

Primary code: `backend/app/dynamo.py:42` (schema selection), `:67` (atomic creation), `:89` (admission/hydration), `:127` (immutable reads), `:146` (owned leases), `:195` (transaction/CAS), `:262` (history metadata), `:269` (unchanged independent validation), `:339` (history hydration). Handler creation flag: `backend/app/cloud_handler.py:34`. Meaningful new coverage: `backend/tests/test_dynamo_split.py:53` onward.

Baseline commit: `fbdaa3825426b9a8ce4b941c8a0ea4e66dff1adc`; tracked application diff was empty at preservation. The manifest records the full initial working tree, including pre-existing untracked toolkit/review files and the new preservation helper. It is not claimed that all untracked files belonged to this implementation.

The original official review is preserved in `evidence/implementation-baseline/official-review.zip`, with per-file SHA-256 values in manifest.json. Its 261 BP evaluations and root ledger remain unchanged. [Official skill invocation provenance](evidence/official-skill-use.md) remains available. Review line references describe the frozen pre-edit source unless explicitly marked as candidate findings.

The ignore rules allow `docs/hackathon/` reports and supporting evidence, including the preserved review archive; unrelated local documentation remains ignored. The owner has now pushed the implementation evidence publicly. Confidential/security/deployment details need an explicit owner curation/history decision. New readiness documentation/tools remain local and uncommitted; no publication remediation was performed automatically.
