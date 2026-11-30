# Deployment readiness

November 30, 2026. **FINAL CANDIDATE DEPLOYED; BOUNDED LIVE WORKFLOW PASSED; DEVELOPMENT AND CLOUD TESTING FROZEN.** Submission deadline: **December 1, 2026, 02:30 IST**.

## Final release checkpoint — supersedes historical checkpoints below

The exact approved candidate change set executed: CloudFormation UPDATE_COMPLETE/EXECUTE_COMPLETE, Lambda Active/Successful at the published candidate digest, all nine identities/parameters/roles/runtime settings unchanged. One health check returned 200 in 2.43 seconds; one fresh v2 workflow passed generation, approval, task completion, independent plan/three-baseline/completion validation, isolation and exact state/history reconciliation. Legacy continuation passed before its 15:39:39 IST expiry and legacy state/history remained unchanged afterward. First approved computation took 3.64 seconds API end to end, with reported solver time 1.347 seconds.

Final phase used 15/16 requests, one session and one computation, with no observed HTTP errors/throttles and no retries. Cumulative usage is 29/30 requests, 2/2 sessions and 2/2 computations. Stop all testing despite one remaining numerical request. Corrected compatibility remains retained for an explicitly authorized rollback. No actual DynamoDB consumed capacity, repeated cold-start reliability or actual billed saving was measured. Projection remains USD 0.274381 within USD 0.50; actual charges are unmeasured.

Development is frozen; no further speculative correction or release is authorized. [Sanitized final results](final-release-results.md) and [local submission pack](submission/checklist.md) are ready. Owner completion remains public-artifact curation, published write-up, public <=3-minute video, eligibility confirmation and submission. Nothing was externally published or submitted by this task.

## Current candidate checkpoint — execution remains gated

Only the tested corrected candidate was published, with registry-returned digest recorded. Change set drystock-lazy-candidate-20261130t074935z is CREATE_COMPLETE/AVAILABLE and passed the existing strict verifier: only the Lambda image URI differs; SAM API Body content is identical. All nine identities, parameters, roles and runtime settings remain unchanged. It has not executed; the live image remains corrected compatibility. No test/build, application edit, smoke request or unrelated image push occurred.

ECR inventory reached seven images; corrected compatibility is retained as the preferred rollback target, with both earlier release images also retained. The owner-accepted oldest-two-original automatic-expiry consequence remains bounded to those originals; no manual deletion or policy change occurred. Projection remains USD 0.274381 within USD 0.50. Remaining smoke: 16 requests, one session, one computation. [Exact candidate change set, evidence and execution approval request](lazy-candidate-release-preparation.md).

## Current corrective release outcome — supersedes earlier checkpoints

The exact approved corrected compatibility change set executed successfully: CloudFormation UPDATE_COMPLETE/EXECUTE_COMPLETE, Lambda Active/Successful at the published corrected digest, all nine resource identities and runtime settings unchanged. Exactly one health request returned HTTP 200 in 1,477.87 ms at November 30, 12:55:48 IST, without retry. This establishes one healthy API observation, not repeated cold-start reliability or first-computation safety. Required old/new compatibility images and the prior candidate remain retained.

Combined smoke usage: 14/30 requests, 1/2 sessions, 1/2 computations. Remaining: 16 requests, one fresh session, one computation. Projection remains USD 0.274381 within USD 0.50; actual charges/capacity are unmeasured. The tested corrected candidate identity/source remain validated; publication, change-set preparation and later exact execution require separate approval. No candidate artifact was published or deployed in this phase. [Successful compatibility evidence and candidate readiness](lazy-compat-release-results.md).

## Final corrective compatibility preparation — execution approval required

Only the tested corrected compatibility image is now published to the existing immutable ECR repository. Change set drystock-lazy-compat-20261130t071143z is CREATE_COMPLETE/AVAILABLE and passed the existing strict image-only verifier. The sole processed-template change is the Lambda image URI; SAM API Body content is identical. Nine resource identities, parameters, roles and runtime settings remain unchanged. The change set has not executed; no new health request or AWS initialization improvement is claimed.

Fresh inventory has six images, preserving both earlier release images. The owner accepted automatic-expiry eligibility for the identified oldest originals, neither active nor required for rollback. Only one corrected publication occurred; the corrected candidate remains local and gated. Existing compatibility digest remains the safe rollback target. No manual deletion or lifecycle/IAM/infrastructure/frontend change occurred. Projection remains USD 0.274381 within USD 0.50; remaining smoke is 17 requests / 1 session / 1 computation. [Exact change set and execution approval request](lazy-compat-release-preparation.md).

## Latest local correction checkpoint — deployment still gated

Lazy OR-Tools loading is locally implemented and validated in two corrected Python 3.12 images. Only optimizer.py and engine.py import locations changed; persistence and handler hashes are unchanged. Both complete backend suites passed 188 tests with 13 existing skips. Matched local initialization fell from 653 to 212 ms (candidate) and 662 to 208 ms (compatibility), while the deferred work increased first-computation time. Real Moto handler computations passed within existing timeout/lease bounds; AWS first-computation safety and the initialization repair remain unverified.

No corrected image was published or deployed. Current live status remains the failed compatibility health check below. ECR has five images; another push makes older originals eligible under owner-attested keep-five. Publication requires resolution of this no-delete conflict and explicit artifact/change-set approvals. Both existing release images remain retained. The updated four-image/full-smoke projection is USD 0.274381 within USD 0.50; actual charges are unmeasured. Remaining smoke ceilings remain 17 requests / 1 session / 1 computation, with renewed execution approval required. [Exact change, measurements, retention consequences and minimal release plan](lazy-solver-validation.md).

## Current recovery outcome — supersedes historical checkpoints below

The owner-approved image-only compatibility rollback reached CloudFormation UPDATE_COMPLETE and Lambda Active/Successful, with all nine resource identities and other processed configuration unchanged. Both release images are retained. Its single health request returned HTTP 503 after 30.51 seconds; no retry occurred. Healthy service recovery is not demonstrated. Combined usage: 13/30 requests, 1/2 sessions, 1/2 computations. No candidate redeployment or new image publication is authorized.

Historical original-image logs also show initialization timeouts. Both exact local images have identical filesystem layers and eager OR-Tools imports; local startup is about 0.70 seconds, so the AWS delay is not reproduced. The smallest proposed corrective experiment is deferring cp_model import until optimize(); it requires approval and is not implemented or a proven repair. No actual capacity savings were measured. Existing USD 0.217193 cost projection remains below USD 0.50; actual charges remain unmeasured. [Rollback, evidence and corrective recommendation](rollback-and-initialization-investigation.md).

## Phase C current outcome — supersedes historical checkpoints below

The approved candidate change set executed successfully: CloudFormation UPDATE_COMPLETE / EXECUTE_COMPLETE, Lambda Active/Successful at the verified candidate digest, all nine resource identities unchanged. The first candidate health request returned HTTP 503; smoke stopped without retry, legacy continuation or v2 creation. Read-only logs show an initialization timeout in the same window; exact cause/correlation remains unverified. No manual rollback occurred. The preserved compatibility image remains available.

Combined smoke usage is 12/30 API requests, 1/2 fresh sessions and 1/2 computations. Remaining allowance is not authorization to resume after failure. The existing USD 0.217193 projection remains below USD 0.50; actual charges are unmeasured. No actual DynamoDB capacity savings were measured. Owner authorization is required before compatibility rollback or renewed diagnostic traffic. [Phase C evidence and approval requirements](release-phase-c.md).

## Current readiness checkpoint — supersedes the earlier snapshot below

### Phase B completed — candidate execution remains gated

The expected non-root operator/deployment chain was renewed and verified. The exact approved compatibility change set executed: CloudFormation UPDATE_COMPLETE / executionEXECUTE_COMPLETE, Lambda Active/Successful on the compatibility digest, all9resource identities unchanged. Fresh API health and one legacy generation/approval/completion workflow passed, with independent plan/3baseline/completion validation and matching authoritative state/history. No IAM/table configuration/frontend/lifecycle change or new image push occurred.

Smoke usage:1fresh session/1computation/11API requests. Remaining combined allowance:1session/1computation/19requests. Legacy continuation session expires November30,15:39:39IST; do not create an extra session or extend TTL automatically after expiry. [Results and sanitized AWS evidence](release-phase-b.md).

Candidate change set **drystock-candidate-20261129t192620z** is CREATE_COMPLETE/AVAILABLE and passed the existing strict image-only verifier; SAM API Body processed content is unchanged. **It has not executed.** Compatibility digest remains the safe post-v2 rollback target. Phase C execution and any manual rollback need explicit approval. Conservative combined cost projection isUSD0.217193withinUSD0.50; it is not an actual bill. No actual DynamoDB consumed-capacity result is claimed.

### Phase A verified — compatibility execution approval required

Owner confirms zero outstanding balance/payments due, November estimatedUSD0.02/Pending, zero credits, billing refresh November30 00:48:58IST, no runtime permissions boundary, and unchanged prior infrastructure. Incremental deployment/smoke approval isUSD0.50 excluding existing recurring charges; it is operational, not AWS-enforced.

Exactly2previously tested images are now published to the existing immutable ECR repository. Inventory moved3->5; all originals remain retained and no extra pushes/deletions/policy changes occurred. Compatibility change set **drystock-compat-20261129t192620z** is **CREATE_COMPLETE/AVAILABLE**, verified by the existing image-only tooling. Processed-template change is solely the function image URI; the listed SAM API Body reevaluation has identical processed content. Nine resource identities and live Lambda code remain unchanged.

**Stopped before execution as instructed.** No compatibility/candidate deployment, API smoke, frontend release, IAM/billing/capacity/TTL/encryption/lifecycle change or actual capacity benchmark occurred. [Verified Phase A evidence and exact registry digests](release-phase-a.md). Next approval is exact compatibility execution plus Phase B health/legacy smoke and candidate change-set preparation within the combined2session/2computation/30request ceiling; candidate execution and rollback remain separate.

### Owner confirmations accepted — November30,2026 IST

Use the existing **regular AWS account**; AWS Settings shows zero projects. No project creation or billing migration is needed or authorized. [Sanitized owner evidence](evidence/release-prerequisites/owner-confirmation-20261130.json) is owner-attested, separate from direct agent reads.

- Owner confirms Mumbai; application/ bootstrap stacks stable and all9original application resources registered. Table ACTIVE, pk/sk String, PROVISIONED5RCU/5WCU, autoscaling off, warm5/5; expiresAtTTL enabled; AWS-owned encryption; table resource policy inactive. PITR/deletion protection remain off and unchanged. Reported item count0is not a session/quota census. Table class is unverified, not a standalone blocker to preserving the table in an image-only release.
- Owner confirms scoped runtime GetItem/PutItem/UpdateItem/Query plus log-write permissions, Lambda service trust, and API Gateway invoke policy restricted to the existing API/routes. Runtime boundary still needs a quick check or approved runtime smoke; no repeat full policy export is needed.
- Owner confirms Basic scanning, Enhanced disabled and keep-five/any-tag lifecycle. Fresh read-only ECR inventory is3images; exactly2new unique image pushes give5, with no existing image expiration-eligible under that rule and no competing pushes. Compatibility retention is viable; freeze additional pushes and check at the approved push boundary. [Inventory](evidence/release-prerequisites/ecr-retention-inventory.json).
- Owner reports outstanding payment made. Settlement, current-month charges/credits/headroom and explicit cost ceilings remain mandatory. Use regular **Billing and Cost Management > Payments/Bills/Credits**, not AWS Settings. Do not enable services, change billing, limits or plan.

**Deployment gates now:** payment/account usability and spending headroom; runtime boundary/effective access; explicit approvals for exactly2image pushes and change-set preparation, each concrete compatibility/candidate execution, bounded API smoke and compatible rollback. No human/CLI DynamoDB identity is required to deploy or exercise the API through its existing service role.

**Optional direct-adapter benchmark gate:** an existing authorized human/CLI data identity plus separate cost/write approval remains unavailable. This does not block an image-only release. Current images do not expose ReturnConsumedCapacity; API smoke alone is not capacity measurement. Any measurement-only Lambda wrapper would require separate approval and validation before publication, not unapproved extra image pushes.

The concise [essential owner checklist and minimal sequence](owner-release-checklist.md) supersedes the earlier owner-action lists below. Proposed reduced API smoke:2fresh sessions/2computations/30requests across both releases, subject to explicit approval. No cloud mutations or new live measurements have occurred.

Provenance: prior readiness work was committed as `5fc0b25`; latest committed handoff is `68bd555`. Agent API denials remain recorded, but owner Console evidence above now supplies the table/runtime/invocation/scanning/lifecycle facts. Mumbai ECR standard storage pricing is verified; actual account spend/headroom is not. No release or live benchmark has begun.

The owner committed/pushed the frozen implementation/evidence as `618b3e2f8aebc71840aaa6feb2dc0376ba66f6d7`. Application source, frontend, SAM template and production Dockerfiles remain unchanged during readiness work. New files are measurement/release tools, tests, sanitized evidence and documentation only; they have not been committed or pushed by the agent.

| Gate | Current result |
|---|---|
| Public artifact audit | Public repository confirmed. No credential-pattern matches detected in tracked/reachable text/ZIP history; confidential reviews/archive, infrastructure identifiers and local paths are exposed. Owner curation/history decision required. [Audit](public-artifact-review.md) |
| Docker | Restored with docker desktop start. Candidate and compatibility Linux/amd64 images built locally; nothing pushed. |
| Python3.12 | Both use3.12.15 and pass imports/compile/stateless health, actual Lambda emulator health,184backend tests/13schema-specific skips each. Explicit image-factory tests verify defaultv2/defaultv1 and complete workflows over both stored formats. |
| Current AWS access | Verified existing drystock-deploy assumed role through its configured chain. Function, stack/template and logs reads succeed. MCP remains the restricted operator connection; no IAM changes or unrelated credentials used. |
| Live health | Fresh GET /api/health returned200OK at2026-11-29 18:05:31UTC (23:35:31IST), about1.57seconds. No sessions/computes created. FunctionActive/last updateSuccessful. |
| Health investigation | Recent log tail contains INIT_REPORT timeout after10000.08ms and a later15221.37ms invocation report. Initialization delay is verified; causal correlation with the earlier HTTP error is incomplete. Current healthy response does not establish cold-start reliability. |
| Live configuration | Owner confirms current table5RCU/5WCU, TTL/key schema/encryption, runtime scoped Allow policy and API invoke restrictions. Prior direct function read verified2048MB/30seconds/x86_64/no schema override. Boundary unverified; no configuration change requested. |
| Release/capacity tools | Offline image-only change-set verifier and gated ReturnConsumedCapacity probe prepared;15local tool tests pass. Defaults/self-tests make no AWS calls. No live capacity benchmark has run. |

**Remaining deployment gates:** regular-account payment settlement/usability, current spending headroom/cost ceilings, runtime boundary/effective-access confirmation, and explicit phase-specific publication/deployment/smoke/rollback approvals. Public-evidence curation remains a submission decision. Human table-data identity and separate experiment approval apply only to the optional direct-adapter benchmark.

Exact denied reads under the verified deployment role: `dynamodb:DescribeTable`, `lambda:GetPolicy`, `apigateway:GET` on HTTP integrations, `freetier:GetAccountPlanState`. Do not broaden IAM automatically; the owner may supply recent console exports. Deployment mutations were not tested as permission probes.

Follow the [compatibility-first release/rollback runbook](compatibility-release-runbook.md), [bounded live capacity procedure](live-benchmark-procedure.md) and [sanitized readiness evidence](evidence/readiness/manifest.json). The old deployment script's PrepareOnly pushes images/creates change sets and does not select the compatibility image; its execution also releases the frontend. It must not be run unchanged for this backend-only staged release.

## Earlier readiness snapshot — retained for provenance

The sections below describe the earlier operator-only inspection and unavailable Docker engine. They are historical where contradicted by the current checkpoint above; the original evidence remains preserved.

## Verified versus unknown

| Evidence class | Established | Limits |
|---|---|---|
| Current source + local execution | Same-table dual-format code, invariant tests, frontend checks/build, modeled capacity comparison | No deployed behavior or AWS performance proof |
| October historical deployment artifacts | Earlier code-only deployment and runtime requests, including storage failures | Not today's image/configuration or current health cause |
| Current read-only AWS MCP | Lambda configuration/policy, log-stream and plan-state reads denied with explicit missing identity-policy allows | No confirmation of runtime policy, actual billing/capacity, code digest or project spend status |
| Current stateless health attempt | Python HTTP read timed out after 20 seconds; earlier browser displayed Internal Server Error | No fresh HTTP status, no proven root cause |

## Exact diagnostic blocker and read requirements

The dry-stock operator authenticates, but its identity policy does not allow the inspected reads. Fresh denied actions are `lambda:GetFunctionConfiguration`, `lambda:GetPolicy`, `logs:DescribeLogStreams` and `freetier:GetAccountPlanState`. Sanitized operation/status evidence is in `evidence/implementation-candidate/aws-read-probe.json`; the earlier broader denied inventory remains in `evidence/live-inspection.md`. No alternate credentials or IAM changes were attempted.

The health root cause cannot be determined without an approved evidence path. Current source health returns before get_store/DynamoDB access (`backend/app/cloud_handler.py:85`), while engine/OR-Tools imports happen during module initialization. Initialization, integration/routing, invoke permission and project status remain hypotheses. The health error is not evidence that the persistence fix will repair the endpoint.

Read permissions needed for a bounded diagnosis, on the named application resources only where scoping is supported:

| Purpose | Read actions |
|---|---|
| Initialization/image/configuration/invoke policy | lambda:GetFunctionConfiguration, lambda:GetFunction, lambda:GetPolicy |
| Recent function errors | logs:DescribeLogStreams, logs:GetLogEvents or logs:FilterLogEvents on the application log group/streams; DescribeLogGroups only if discovery is needed |
| HTTP integration/routes/stage | apigateway:GET on the known HTTP API's integration/route/stage resources |
| Exact deployed template | cloudformation:DescribeStacks, ListStackResources, GetTemplate on the known stack |
| Existing table prerequisites | dynamodb:DescribeTable, DescribeTimeToLive; DescribeContinuousBackups for recovery verification |
| Runtime policy evidence | Owner-provided approved policy export, or narrowly scoped iam:GetRole, ListRolePolicies/GetRolePolicy, ListAttachedRolePolicies/GetPolicy/GetPolicyVersion as applicable |
| Project plan | freetier:GetAccountPlanState, or owner confirmation in AWS Settings |
| Later capacity/latency evidence | Bounded cloudwatch:GetMetricData/ListMetrics and application ReturnConsumedCapacity instrumentation, separately approved |

These are read requirements, **not instructions to modify permissions**. Use an already approved route or owner-provided evidence. There is no `dynamodb:TransactWriteItems` IAM action; transaction members use underlying actions. The final candidate requires only the existing repository-reference runtime actions GetItem, PutItem, UpdateItem and Query. It does not require ConditionCheckItem, BatchGetItem, Scan or DeleteItem at runtime. Current live grants/conditions remain unverified. See [AWS authorization reference](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazondynamodb.html).

The owner must confirm selected Region at AWS Settings > View all projects > Overview > Additional Info > Region and plan/spend status at AWS Settings > Billing. The configured selected Region is ap-south-1. Explicit identity-policy denials do not establish a spend-limit pause.

## Local package gate

Backend tests ran on Python 3.14.6. The deployment Dockerfile targets Python 3.12. Frontend tests, type checking, lint and production static build passed. Docker CLI exists, but the Docker Desktop Linux engine pipe is unavailable; no backend container build/import smoke was possible. Before any release, build the unchanged Dockerfile locally and run a health/import smoke in the target Python 3.12 image with dependency versions fixed. No image was pushed and no cloud build was started.

## Compatibility release protocol, only after separate deployment approval

1. Restore a healthy inspected baseline and obtain approved read evidence. Confirm actual table key schema/TTL, function timeout/memory, IAM conditions and resource identities. Do not infer these from historical artifacts.
2. Build/test an immutable compatibility image of this code that creates v1 (`DRYSTOCK_SESSION_SCHEMA=1`) and can read/write v1/v2. The local-only wrapper `sam/Compatibility.Cloud.Dockerfile` bakes this flag into a derivative of the candidate image, allowing a future image-only compatibility release without adding a SAM environment property. First confirm the actual Lambda environment does not override it. Any runtime configuration change would require separate approval/review. Preserve the compatible image digest as the rollback target.
3. Review mixed invocation handling and drain old in-flight requests before enabling v2 creation. The existing 30-second function timeout/35-second lease relation remains unchanged. The pre-change binary must not receive v2 sessions.
4. Prebuild backend and frontend before any resource mutation. Review the proposed code-only release/change set: same table, keys, TTL, IAM, capacity, API throttles, bucket and distribution; no additions, replacements or deletions. Existing deployment script performs backend mutation before frontend checks, so run checks first and do not bypass its infrastructure guard.
5. After explicit authorization, enable v2 creation with compatible rollback available. Perform a bounded new-session workflow, legacy-session continuation, stale-command and owned-lease smoke. No enumeration or migration of other sessions.
6. Collect operation-level actual consumed capacity and correct workflow outcomes, plus API/Lambda latency/throttle evidence, at unchanged infrastructure settings. Compare equivalent baseline/candidate cohorts. Current approval does not authorize these cloud workflow mutations or cloud benchmarks.
7. Stop/revert creation mode on unexpected integrity, expiry, quota, hydration or response-size failures. Use the compatible image; retain existing v2 readers until their normal four-hour expiry. Never roll back blindly to the original image or reset/delete sessions to conceal failures.

The current creation flag is a local configuration capability, not proof that an existing deployed environment-variable change is authorized or that a compatible image has already been built. No deployment/rollback commands have been executed.

When the local Docker engine becomes available, these commands build local images only (no push/deploy):

```powershell
rtk proxy docker build -f sam/Cloud.Dockerfile -t drystock-persistence:candidate .
rtk proxy docker build -f sam/Compatibility.Cloud.Dockerfile --build-arg CANDIDATE_IMAGE=drystock-persistence:candidate -t drystock-persistence:compat .
```

Run stateless health/import smoke tests inside both images, and verify compatibility mode creates v1 in an isolated local DynamoDB double. The current code-level compatibility tests already cover v1-creating readers of v2; the image-level checks remain pending. These commands were not executed because the local engine is unavailable.

## Acceptance and submission gates

- Local correctness: passed. Same modeled workflow produces identical API values and independently valid optimization output.
- Local architectural result: passed. META stays below 1 KiB; immutable results are not rewritten on status transitions; transactions and compatible legacy handling remain.
- Target runtime/image and real IAM/configuration: pending.
- Healthy live API and approved smoke/capacity evidence: pending. Live latency/read overhead must meet owner-agreed acceptance limits; slower Moto timings are disclosed, not dismissed as a production speedup.
- Worst-case response size/history hydration and real concurrent SDK/retry behavior: require bounded live/target-runtime validation.
- Participant eligibility facts, code/public write-up and <=3-minute video with working public links: owner/submission work still required. Local reports are confidential; curate public evidence.
- No feature expansion is needed. Prefer the tested bounded slice. Freeze scope now, reserve the final four hours (from November 30, 22:30 IST), and describe local results honestly if live proof remains unavailable. No guarantee of acceptance or winning is implied.
