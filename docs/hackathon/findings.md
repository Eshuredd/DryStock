# DryStock verified findings
Implementation addendum, November29,2026: original findings below cite frozen commit `fbdaa3825426b9a8ce4b941c8a0ea4e66dff1adc`. Approved local code now addresses F01 and the immutable-result rewrite portion of F03 for new v2 sessions. Legacy sessions retain their layout; eager frontend history, mutable scenario/event writes and other review gaps remain. F02live capacity adequacy and F04health/observability remain unverified. This is not a fresh official BP reassessment or a declaration of deployed remediation. See [implementation results](implementation-results.md), [measured trade-offs](benchmark-results.md) and [release blockers](deployment-readiness.md). Original review and ledger are hash-preserved.

CONFIDENTIAL — November 29,2026. Run20261129T125342Z-d7q4. Official AWS skill full review; evidence ledger at repository root. **14 consolidated findings:0 Critical,3 High,8 Medium,3 Low.** Multiple BP gaps can share one root; they are not separate incidents.

Confidence is confidence in the stated source finding, not proof that the same code/configuration is deployed today. Severity uses the skill's Impact×Likelihood matrix. [Live inspection limits](evidence/live-inspection.md) apply to every finding. Exact anchors below are repository-relative file:line references; reviewed source, original artifacts and the full per-BP quotes are preserved locally.

## F01 — High: growing full-item quota and lease writes
**Confidence High; Impact Moderate, Likelihood High. Pillars Reliability/Performance/Cost/Sustainability.**

**Evidence/current behavior:** `backend/app/cloud_handler.py:93-97` sends authenticated GET through charged load. `backend/app/dynamo.py:75-84` reads STATE strongly then increments its top-level request counter;`:95-109` changes lease/compute attributes on that same large item. Quota accounting is a legitimate protection; coupling it to the plan's byte size is the waste. AWS charges a partial UpdateItem against full item size. Historical offline generated-state GET20 WU is a model, not a new live result.

**AWS reference:** [REL04-BP03 Do constant work](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp03.html), quoted control-work outcome: “Your payloads are fixed in size”; [DynamoDB accounting](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html). LedgerS02.

**Improvement/impact:** move quota/lease attributes to bounded schema-versioned META, preserving all atomic conditions and expiry; control-write cost becomes independent of full result size. **Measure:** item bytes and actual WU per request/admission/release over the entire supported-input range; total units per correct workflow. **Complexity:** Medium6–10 h for counters alone; High for primary full design. **Deployment risk:** mixed schemas/rollback. **Regression risk:** quota replenishment, recreating expired META, unowned lease release, broken simultaneous final admissions. [Plan](implementation-plan.md) includes fail-closed and compatibility gates.

## F02 — High: admitted workload is not aligned to storage capacity
**Confidence High in source; live capacity unverified. Impact Moderate, Likelihood High. Pillars Reliability/Performance/Cost/Sustainability.**

**Evidence/current behavior:** `sam/cloud-template.yaml:27-28` declares5 RCU/5 WCU;`:38` admits2rps/burst4; operations have unequal and growing write weight. `artifacts/cloud-update/storage-failures.log:1-2` records historical live throughput failures; current incidence not measured. Small-counter counterfactual in the historical model still averages11.60 WU/s under its paced workload.

**AWS reference:** [REL05-BP02 Throttle requests](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp02.html), anti-pattern “Throttling considers request rate but ignores request size or complexity.” Also PERF03-BP02, COST06-BP02, COST08-BP02, REL07-BP03. LedgerS01/S05/S29/S33/S53.

**Improvement/impact:** reduce work first, define actual admitted route/input mix, then choose adequate provisioned/scaled or on-demand capacity. On-demand is the fallback, not a cost cap. **Measure:** offered requests/bytes, actual consumed units, service throttle reasons, unexpected503versus intentional429, completed workflows and latency. **Complexity:** Low billing property; Medium reviewed release path2–4 h after prerequisites. **Deployment risk:** guard bypass, unreviewed bill growth or replacement. **Regression risk:** unrelated resource/config changes; apparent success achieved by rejecting more work. No capacity change performed.

## F03 — Medium: duplicated result rewrites and eager, incomplete history enumeration
**Confidence High in source; page-boundary consequence conditional. Impact Moderate, Likelihood Medium. Pillars Performance/Cost/Sustainability.**

`dynamo.py:123-158,165-169` duplicates latest plan/comparisons/scenario in STATE and PLAN and transactionally rewrites them for status changes. `:230-235` strongly queries full PLAN records with Limit30, ignoring continuation. `frontend/app/page.tsx:75-87` fetches history for unrelated tab/revision/latest changes. Stored data loss is not established; enumeration can be incomplete at a query-page boundary.

Reference [PERF03-BP04 query performance](https://docs.aws.amazon.com/wellarchitected/latest/framework/perf03-bp04.html) and [SUS04-BP01](https://docs.aws.amazon.com/wellarchitected/latest/framework/sus04-bp01.html), anti-pattern “Storing multiple copies of the same data across different systems.” LedgerS01/S06.

Store immutable results once, transition small metadata atomically, lazy-load bounded summaries and hydrate detail. Measure transactional bytes/WU, RU, history fetch count, response bytes and complete multi-page enumeration at equal workflow correctness. Complexity Medium for lazy fetch4–8 h; High for schema normalization. Deployment risk: compatibility/hydration round trips. Regression risk: stale authority, historical-plan execution, missing supersession/audit events. Projection alone does not reduce full-item read units.

## F04 — Medium: incomplete operational signals and source-managed alerts
**Confidence High for IaC/instrumentation omissions; live external controls unknown. Impact Moderate, Likelihood Medium. Pillars Operations/Security/Reliability/Performance/Sustainability.**

`cloud_handler.py:119-120,149-154` provides invocation identity in results and sanitized failures, but no successful-route phase/capacity/retry instrumentation. `:83-85` is static health. Complete `sam/cloud-template.yaml:16-154` declares logs3days but no API access-log configuration, traces, operational dashboards/alarms/notification routes. AWS vended metrics may exist automatically; external controls could exist. One current health browser response was an internal-error body, cause unknown.

References [OPS01-BP03 dependency telemetry](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops01-bp03.html), [REL06-BP03 alarming](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel06-bp03.html), [SUS03-BP01](https://docs.aws.amazon.com/wellarchitected/latest/framework/sus03-bp01.html): “Compare pre-optimization and post-optimization RUE metrics to quantify improvements.” LedgerS04/S07/S08/S12/S17/S31/S32/S37/S38/S41/S42/S45/S55.

Define intended workload/KPIs and redacted route/status/phase/capacity correlation, actionable alerts and owned playbooks. Measure detection/recovery time, telemetry coverage, false alerts and resource units per correct workflow. Complexity Medium4–8 h minimum evidence instrumentation; broader controls later. Deployment risk: new logging/metric permissions or cost. Regression risk: secret/high-cardinality logs, latency overhead, misleading static-health interpretation. No monitoring resources created.

## F05 — High: release gates follow backend mutation and application rollback is manual
**Confidence High. Impact Severe, Likelihood Low. Pillars Operations/Reliability/Security.**

`sam/Deploy-Cloud.ps1:144-147` executes backend before frontend lint/typecheck/build`:161-166`; no enforced backend functional/resilience gate precedes execution. `sam/cloud-template.yaml:46-68` uses unversioned function deployment without alias/canary or application-health rollback. Existing change-set/replacement/permission guards are strong but do not detect a logically bad application image. Whole-demo unavailability from a bad accepted release is a risk, not an observed diagnosis of today's health error.

References [OPS04-BP01](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04-bp01.html), [OPS04-BP02](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04-bp02.html), [REL08-BP02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel08-bp02.html): “A test failure halts or rolls back the deployment”. LedgerS09/S10/S24/S25/S34.

Build/test both artifacts before mutation; retain compatible known-good releases; test application-health rollback and release contracts. Measure pre-mutation failure containment, mixed-release failures and recovery time in isolated approved exercises. Complexity Medium8–16 h; alias/canary optional separate infrastructure work. Deployment risk: changes to integration/alias/permissions. Regression risk: incompatible rollback schema, half-published frontend/backend, false health-triggered rollback. Preserve current deploy safeguards.

## F06 — Medium: build provenance and dependency resolution are not fully reproducible
**Confidence High. Impact Moderate, Likelihood Medium. Pillars Security/Operations.**

`sam/Cloud.Dockerfile:1-3` starts from a mutable Python tag and installs cloud requirements; `sam/requirements.txt:2-3` and `sam/cloud-requirements.txt:1-2` do not consume a complete platform-specific transitive/hash lock. Deployment captures resolved digest, but build inputs can differ over time. No exploited vulnerability or malicious package is established.

References [SEC06-BP04 Validate software integrity](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec06-bp04.html), OPS04-BP03/SEC06-BP02/SEC11-BP06. LedgerS10/S19/S25. Use reviewed base digest, Linux-resolved manifest/hash lock and supported OCI provenance/scan evidence with an update process. Measure rebuild dependency-manifest equivalence and integrity verification, not assumed byte-identical timestamps. Complexity Medium4–8 h. Deployment risk: unavailable platform wheels/base updates. Regression risk: pinning vulnerable versions indefinitely, OR-Tools ABI incompatibility. Lambda ZIP signing must not be assumed to enforce image integrity.

## F07 — Medium: ambiguous HTTP commands cannot recover by a durable operation identity
**Confidence High. Impact Moderate, Likelihood Medium. Pillar Reliability.**

`dynamo.py:145` generates a new transaction ClientRequestToken for each commit;`:164` generates a new plan ID. This protects an individual SDK call's retries, not a later identical HTTP command after a lost acknowledgment. Current frontend deliberately reconciles and never replays POST (`authority.ts:98-137`); no corrupt lost-update race proved. Admission at`dynamo.py:95-105` can also spend an attempt and leave a35 second lease if global admission fails before `cloud_handler.py:116` cleanup begins.

Reference [REL04-BP04 idempotency](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html): “without creating duplicate records.” LedgerS02. Add session/request-hash/revision/epoch-bound operation IDs with atomically persisted outcomes, and explicit tested admission cleanup semantics. Measure one effect/charge under concurrent duplicates/lost acknowledgments and bounded recovery after failed admission. Complexity High12–20 h; separate from primary scope. Deployment risk: API/storage contract expansion. Regression risk: key collisions/reuse, quota bypass, returning stale outcomes across epochs. Keep current CAS/transactions and no-blind-replay policy.

## F08 — Medium: solver timing is narrower than request deadline and effective retry behavior
**Confidence High in source; actual deadline exhaustion/cold-start penalty unverified. Impact Moderate, Likelihood Medium. Pillars Reliability/Performance.**

`optimizer.py:15-47` constructs assignments/model before starting solve timer. `engine.py:93-99` then runs baselines/validation. `cloud_handler.py:113-117` checks remaining time once then grants five solver seconds;`:40` constructs a default SDK client without explicit deadline/retry policy. `frontend/lib/authority.ts:57-64` cancels obsolete reads but does not set an elapsed-time deadline. Eager import via`cloud_handler.py:10` loads OR-Tools on noncompute cold paths, but its cost is unmeasured.

References [REL05-BP05 client timeouts](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp05.html), REL05-BP03/REL04-BP01, PERF02-BP02/PERF05-BP02. LedgerS02/S29/S30/S42/S45. Measure all phases/cold and warm cohorts at maximum admitted input; define explicit bounded SDK/client timeouts/retries and reserve validation/commit margin before deriving a solver budget. Complexity Medium6–10 h. Deployment risk: new rejection/timeout behavior. Regression risk: reduced optimization quality, retry storms, abandoning committed writes or stale lease cleanup. Do not lower memory or promise faster cold starts without evidence.

## F09 — Medium: cloud API contract is duplicated without an explicit evolution boundary
**Confidence High. Impact Moderate, Likelihood Medium. Pillar Reliability.**

`cloud_handler.py:18-31` types request models, while response assumptions reside separately in`frontend/lib/types.ts`; `sam/cloud-template.yaml:63` supplies an unversioned proxy route. Shared behavior tests exist, but a complete deployable cloud response schema/compatibility gate is absent from this path. Reference [REL03-BP03 service contracts](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel03-bp03.html), ledgerS28. Publish/generate the cloud contract and test old/new frontend/backend compatibility; version only when needed. Measure schema/compatibility cases and breaking changes caught before release. Complexity Medium4–8 h. Deployment risk: rollout sequencing. Regression risk: mistaking local FastAPI OpenAPI for cloud contract or rejecting previously valid responses.

## F10 — Medium: shared demo quotas do not provide per-client fair admission
**Confidence High in source, attack likelihood/context Medium. Impact Moderate, Likelihood Medium. Pillar Security.**

`cloud_handler.py:87-93` issues sessions before bearer authentication; missing Origin is intentionally allowed for nonbrowser clients. `sam/cloud-template.yaml:38,87-114` declares global rate controls but no inspected/fair-admission path. Strong capabilities, validation, session/global quotas already limit blast radius; CORS is not authentication. A client can consume shared admission allowance and deny later judges access without gaining another session's data.

Reference [SEC05-BP03 inspection-based protection](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec05-bp03.html), ledgerS18. Evaluate narrow per-client admission/fairness or an inspected gateway path, including direct API bypass. Measure legitimate admission success under a bounded approved abuse simulation, false positives and quota exhaustion behavior. Complexity Medium4–8 h; HTTP API WAF association limitations require architecture review, not blindly copying a REST API setting. Deployment risk: edge/API/IAM scope. Regression risk: blocking judges behind NAT, trusting spoofable headers or weakening guest access. No abuse traffic executed.

## F11 — Medium: representative load/failure proof and diagnostic runbook remain incomplete
**Confidence High. Impact Moderate, Likelihood Medium. Pillars Reliability/Performance.**

`backend/tests/dynamo_capacity_model.py:37-41` explicitly limits its synthetic budget model; `sam/dynamo_capacity_audit.py:27-30,54-55` reuses computed fixtures. `artifacts/cloud-update/THROTTLING.md:106` does not claim fixed live concurrent success. Existing CAS/failure tests are valuable but do not prove candidate AWS behavior under representative concurrent routes/input/history. Reference [REL12-BP03 scalability tests](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel12-bp03.html), REL07-BP04/REL12-BP01/BP04, ledgerS33/S39. Follow the bounded [benchmark plan](benchmark-plan.md) and owned diagnostic playbook. Measure correct workflow throughput, tail latency with n, conflicts, retries and recovery per injected boundary. Complexity Medium4–8 h harness plus approved live window. Deployment risk: none for offline checks; live traffic can disrupt quotas/capacity. Regression risk: passing simplistic doubles while missing distributed behavior or manufacturing improvement by unequal workloads.

## F12 — Low: cost model lacks whole-workload unit economics
**Confidence High; Impact Minor, Likelihood Medium. Pillar Cost.**

`artifacts/cloud-update/THROTTLING.md:63-75` models DynamoDB scenarios and excludes several components; source optional budget at`cloud-template.yaml:137-146` is not a resource-efficiency target. Reference [COST05-BP03 TCO](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost05-bp03.html), COST01-BP02/COST02-BP02/COST04-BP01/BP02/COST05-BP02/COST06-BP01, ledgerS05/S46/S47/S49/S50. Add fresh rates and compute/API/edge/transfer/storage/log/operations costs per successful workflow. Measure coverage and error against authorized billing evidence. Complexity Low2–4 h; no deployment needed. Risks: stale prices, false precision, confusing credits or fictional avoided loss with actual savings.

## F13 — Low: temporary infrastructure lacks explicit owner/retirement review metadata
**Confidence High in templates; Impact Minor, Likelihood Medium. Pillar Cost.**

`cloud-template.yaml:32,44,64,74,86,114` tags project/environment but omits owner/review date; `bootstrap-template.yaml:24,42,61` similar. Reference [COST03-BP01 resource lifetime](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost03-bp01.html), ledgerS48. Record owner, dependencies and post-event keep/delete decision; retention/TTL already exist. Measure ownership coverage and completed review. Complexity Low<1 h documentation; tags need later infrastructure review. Deployment/regression risk: accidental premature cleanup or deleted evidence. No resources created or deleted; owner makes any later retirement decision.

## F14 — Low: local SAM guide conflicts with newer deployment documentation
**Confidence High; Impact Minor, Likelihood Low. Pillar Operations.**

`sam/README.md:17` retains no-deployment wording, while`DEPLOYMENT.md:5-24` documents a later cloud deployment;`.gitignore:18` ignores docs. References [OPS05-BP01 runbooks](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops05-bp01.html), OPS07-BP03, ledgerS11/S13. Label historical/local versus current cloud paths; curate approved redacted evidence for eventual publication. Measure a fresh reader reproducing the intended safe workflow and submission links resolving. Complexity Low<1 h. No deployment needed. Regression risk: exposing identifiers/findings or accidentally publishing ignored private evidence. Existing docs unchanged under this task.

## Independently verified strengths and rejected stale findings
- CAS/internal version plus transactions already protect stale state/history updates (`dynamo.py:138-152`); no simple concurrent lost-update corruption proved.
- Request/lease attribute updates do not overwrite the JSON state field; resets retain quota counters. Expiry is checked independently of TTL deletion.
- Thirty-five-second lease versus thirty-second function timeout is an existing protection, not a demonstrated stale-release vulnerability under current source settings.
- UI uncertainty handling, authoritative refresh and out-of-order-response rejection are implemented/tested; old stale-approval defects are not repeated as current gaps.
- Source runtime/deployment/service roles are scoped and separate; no current least-privilege violation established. A hypothetical IAM action named dynamodb:TransactWriteItems must not be invented; transactions authorize underlying item actions.
- Private S3/OAC/TLS and DynamoDB default AWS-owned encryption are strengths. SSEEnabled:false is not plaintext storage.
- Temporary fictional sessions/sample reproducibility do not automatically justify production backup/PITR or multi-Region DR requirements. No prohibited Region/Lambda@Edge/StackSets changes proposed.
- Memory waste, cold-start improvement, current AWS bill, paid tier, external alarms/CloudTrail/GuardDuty and current infrastructure drift remain unverified.

## Discrepancy classification
**Verified repository discrepancy:** local SAM wording versus newer deployed-demo docs; reported113versus118 backend-test counts in different documentation sections are historical claims, not a fresh count. **Historical source/deployment comparison:** retained October change-set/template/resource/digest snapshots document an old deployment, not today. **Current source/live behavior discrepancy:** source static health returns success before store access; the browser observed an internal-error body. Code/configuration identity and cause cannot be established with denied reads. **Infrastructure drift:** unverified; no drift-detection mutation was started and no resource difference is invented.
