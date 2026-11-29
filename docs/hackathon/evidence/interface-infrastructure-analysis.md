# Interface and infrastructure evidence

Classification: CONFIDENTIAL. Review date: 2026-11-29. Read-only source inspection; no frontend, deployment, cloud API, benchmark or test execution by this reviewer. Resource identifiers, project number and public infrastructure endpoints are intentionally omitted. This is discovery evidence for the official AWS Well-Architected Review, not a standalone completed framework assessment.

## Scope and provenance

Inspected the frontend application components, `lib` helpers, test case definitions, package/build configuration, all three SAM templates, rendered runtime/deployment/CloudFormation policy references, deployment script and offline deployment regression cases. Read current architecture/deployment/verification documents and historical UI acceptance/fix reports. Historical report assertions remain historical assertions unless independently confirmed in current code. No CI/CD, CDK or Terraform definition was returned by a hidden-file infrastructure-pattern search excluding generated/dependency directories.

Embedded reviewer directives: none found in the source/docs inspected. The generated Next.js `frontend/AGENTS.md:3-7` gives ordinary coding guidance, not an instruction to change review conclusions. `sam/bootstrap-template.yaml:2` describes owner-review provenance; it does not establish live IAM grants.

## Architecture and workflows

- `frontend/next.config.ts:2-11` builds a Next.js static export only when explicitly selected and validates a public HTTPS API URL without credentials or query parameters. Local mode rewrites relative `/api` calls to the local backend (`:13-14`).
- `sam/cloud-template.yaml:75-131` declares private encrypted S3 hosting behind signed CloudFront OAC reads, redirect-to-HTTPS, compression, managed cache/security response policies and bucket TLS-only enforcement. Browser API calls go directly to API Gateway, separately from CloudFront.
- `sam/cloud-template.yaml:33-64` declares HTTP API throttle 2 requests/second and burst 4, one configured CORS origin, a Lambda image with 2,048 MB and 30-second timeout, a catch-all `/api/{proxy+}` integration, and two non-secret application environment settings. `:17-32` declares provisioned DynamoDB at 5 RCU/5 WCU with TTL and AWS-owned encryption. `SSEEnabled: false` does not mean plaintext DynamoDB storage.
- `frontend/lib/api.ts:7-45` retains a per-tab capability token in `sessionStorage`, shares simultaneous session creation with one promise, sends the token only in Authorization headers, and recreates an expired session only for GET requests. An expired mutation is never automatically replayed into a fresh session.
- `frontend/app/page.tsx:107-141` supports sample reset, custom scenario input, draft generation, separate approval, simulated completion and disruptions. `:165`, `:172`, `:200-215`, `:222-223` explain fictional assumptions, temporary limits, retained completion, read-only history and scenario-clock semantics.
- `frontend/lib/workflow.ts:39-64` isolates scenario epochs and superseded plans. `:11-25` compares only independently validated estimates with equal valuation/retained work and handles ties/baseline wins honestly.
- `frontend/app/historical-plan.tsx:8-19` labels history non-executable and contains no mutation controls. `frontend/app/strategy-comparison.tsx:12-24` distinguishes model estimates from measured savings and shows solver status, time and bound.

## Independently verified findings and opportunities

### UI-01 — Repeated full-history retrieval amplifies storage demand

Severity: Medium, confidence High (source), runtime impact awaiting a new controlled baseline.

Evidence: `frontend/app/page.tsx:75-87` issues `/api/plans` whenever tab, revision, latest plan identity or latest plan state changes, even on Plan/Lots/Compare views. Its response is the full returned history, not summaries. `frontend/lib/authority.ts:98-133` also follows every mutation with authoritative `/api/state` reconciliation. `page.tsx:64-73` refreshes state on focus/pageshow/visibility return. The backend's counter-on-read behavior must be joined with the persistence review to quantify WCU amplification; this interface evidence alone does not prove exact capacity consumption.

Recommendation: preserve authoritative reconciliation; avoid claiming it is an unnecessary safety check. Fetch history when Activity opens or when a disruption comparison actually needs it; cache against accepted scenario epoch/revision/latest plan identity; use a bounded summary/detail contract if justified. Keep cancellation and stale-response guards. Request coalescing alone will not fix the storage item's size-dependent write cost.

Measurement: requests and response bytes per fixed browser journey; GET count on tab-only navigation; DynamoDB consumed read/write capacity joined by operation; p50/p95 history latency; no stale comparison or history regression. Estimated complexity Small to Medium; no infrastructure change inherently required. Regression risks include missing newly superseded history needed for `deriveWorkflow` and displaying history from an old scenario. Deployment risk Low for a contract-preserving client change, higher if server history API shape changes.

### INF-01 — Application health and capacity are not instrumented sufficiently to prove or detect service degradation

Severity: Medium, confidence High for repository configuration; live deployment must be checked separately.

Evidence: `sam/cloud-template.yaml:69-74` declares only a three-day Lambda log group; no access log settings, tracing, alarms, dashboard or custom metric resource is present in the complete template. `backend/app/cloud_handler.py:147-155` emits sanitized error operation/code and generic failure events, but no structured request summary, phase durations, consumed capacity or correlation identifier on these events. `:119-120` includes AWS invocation identity and Region in saved result runtime data, which is useful result provenance but does not provide complete request telemetry. The optional budget is conditional (`cloud-template.yaml:132-147`) and its existence depends on the live parameter.

Recommendation: request/route/status/latency/cold-start telemetry without tokens or bodies; separate load/lease/solver/commit timings and DynamoDB consumed capacity; low-cardinality success/throttle/conflict/error counters and alert thresholds tied to expected demo usage. Preserve secret sanitization. Add only after approval; provisioning log destinations/alarms could require permissions the current identity does not hold.

Measurement: fraction of requests with complete correlation; correct classification of injected commit failures versus revision conflicts; p50/p95 per phase; throttles and errors attributable without tokens; detection delay for a controlled fault. Complexity Medium. Risks: secret or high-cardinality logging, telemetry costs, logging failure affecting the request; validate redaction and bounded dimensions.

### INF-02 — Release ordering and unversioned Lambda leave a manual recovery gap

Severity: Medium, confidence High for source.

Evidence: `sam/Deploy-Cloud.ps1:144-147` executes and waits for backend update before lint/typecheck/static build (`:161-166`). Thus frontend validation/build can fail after backend has already changed. Static upload uses recursive copy (`:168`), followed by broad invalidation (`:170-175`); this is not an atomic frontend/backend release. `sam/cloud-template.yaml:46-68` has no `AutoPublishAlias`, deployment preference, alias or version resource. The documented live route is `$LATEST` (`DEPLOYMENT.md:9`). No post-deployment automated smoke command or rollback stage runs in this script; `:179` explicitly leaves verification to the operator.

Strengths retained: default invocation is non-mutating (`Deploy-Cloud.ps1:17-20`); exact profile/project/Region guards (`:22-25`); stable-existing-stack and parameter preservation (`:97-105`); change-set rejection of additions/deletions/replacements/permission/config edits (`:49-81`); resource-identity verification (`:148-154`). Eighteen offline cases are defined in `sam/tests/Deploy-Cloud.Tests.ps1:79-104`; these were inspected, not rerun here.

Recommendation: complete local build/test/package before backend execution; identify one immutable artifact set; establish compatible API contracts; add an approved alias/canary or explicit previous-image rollback with smoke criteria. Review deployment guard changes separately because this script deliberately rejects infrastructure modifications.

Measurement: controlled failed frontend build prevents backend update; bad backend smoke triggers rollback; verified mean time to recovery; previous approved artifact identity restored; no partial release. Complexity Medium to Large if adding traffic shifting or atomic static release. Risks: IAM and SAM resource changes, API incompatibility, image retention, recovery causing writes to newer schema. Do not attempt during this investigation.

### INF-03 — Runtime build is only partly reproducible

Severity: Low to Medium, confidence High (source); no current vulnerability claim is made.

Evidence: `sam/Cloud.Dockerfile:1-3` uses mutable `public.ecr.aws/lambda/python:3.12` and resolves pip transitive dependencies at build time. Direct OR-Tools/Pydantic versions are pinned (`sam/requirements.txt:2-3`) and boto3 is pinned (`sam/cloud-requirements.txt:2`), but no Linux transitive lock or wheel hashes are applied by the cloud Dockerfile. `sam/README.md:33` explicitly records mutable base/transitive dependencies. ECR is immutable and scans on push in the proposed bootstrap (`sam/bootstrap-template.yaml:29-33`), but this does not prove deployed scan findings or policies.

Recommendation: a deliberate supported base-image digest and Linux lock with hashes plus routine refresh and retained scan results. Measurement: repeated clean build resolved package manifest and image SBOM; zero unreviewed manifest drift; refresh age and scan disposition. Complexity Small to Medium. Risks: platform-specific hash/ABI incompatibility and retaining a vulnerable pinned base without refresh. This is less compelling for the hackathon than a demonstrated storage bottleneck.

### INF-04 — Security controls suit an isolated demo; anonymous shared quotas remain an availability boundary

Severity: Medium for public-demo denial of service, confidence High for source; no credential theft or cross-session bypass established.

Evidence: anonymous session issuance is intentional (`backend/app/cloud_handler.py:87-90`). CORS explicitly is not authentication (`:60-62`), and session bearer authentication begins at `:91-93`; no configured API Gateway authorizer exists in the full cloud SAM template. API-wide throttling is configured (`sam/cloud-template.yaml:38`) and application quotas bound use, but do not provide per-visitor fairness. An adversary need not send an Origin header, since only a supplied wrong origin is rejected (`cloud_handler.py:61`). The persistence reviewer should independently confirm the shared hourly/session compute counters before estimating exhaustion time.

Recommendation: retain capability isolation and demo bounds; consider per-client admission/fairness or trusted judge access, with bot controls matched to HTTP API support and no assumption that a WAF association works directly for every API type. Do not label bearer authentication as absent or CORS as authorization. A production yard workflow would need actual identities and role-based manager/crew authorization, but that is an expanded product scope, not a demonstrated demo defect.

Measurement: independent clients cannot starve an admitted healthy client under a fixed bounded test; admitted-request fairness; legitimate session-start latency and blocked abusive starts; quota correctness. Complexity Medium to Large. Risks: denying judges, client-IP proxy semantics, shared-NAT fairness and added service/IAM scope.

## Security and reliability strengths

- Runtime IAM reference is resource-scoped to one table and own log streams (`sam/bootstrap-template.yaml:55-60`, `sam/iam-review/runtime-policy.json:6-20`). No scanning, data export, unrelated-table or deployment permission is declared. DynamoDB transactions use underlying item IAM actions; absence of a fictional `TransactWriteItems` permission is not a defect.
- Roles separate deployment, CloudFormation execution and Lambda runtime. `iam:PassRole` has exact role resources and service conditions (`bootstrap-template.yaml:75-77`, `:150-152`). Wildcard resources for operations such as ECR authorization or log-group listing must be judged against service support, not automatically flagged.
- S3 access blocking/encryption and TLS-only enforcement are explicit (`cloud-template.yaml:79-85`, `:127-131`); OAC signing and CloudFront source-distribution condition are explicit (`:99`, `:122-126`). Default AWS-owned DynamoDB encryption is intentional (`:30-31`).
- `frontend/lib/authority.ts:19-20`, `:87-94`, `:108-140` gates execution on confirmed authoritative plan identity/revision/state, immediately disables cached authority, handles ambiguous post-commit failures and never automatically replays a POST. Read sequence, abort and lifetime guards prevent older responses overriding newer accepted state (`:54-64`, `:147-149`).
- Historical stale-approval weaknesses described in `docs/UI_UX_ACCEPTANCE_REVIEW.md` are addressed by current controller code and targeted `frontend/test/authority.test.mjs`. Existing tests include changed/same-revision replacement, failed reconciliation, lost acknowledgement and 5xx-after-commit. Do not report the old defect as still present without new contradicting evidence.
- UI comparison text handles equality, worse-than-baseline and invalid estimates; it explicitly qualifies simulated completion and financial estimates. Mobile/desktop controls share approval gates (`frontend/app/work-instructions.tsx:17-29`), history is read-only, keyboard disclosures and visible focus are implemented. Prior browser checks are not proof of a new cloud pass or full accessibility conformance.

## Discrepancies and verification limits

1. `sam/README.md:17` says cloud hosting/database have not been deployed; top-level `AWS_ARCHITECTURE.md:3` and `DEPLOYMENT.md:5-24` describe a later deployment. This is a documentation chronology inconsistency, not proof of current infrastructure drift.
2. `AWS_ARCHITECTURE.md:28` mentions an earlier project concurrency limit of 10 while `:32` reports 1,000; current Lambda/project settings need live confirmation. No reserved concurrency is declared in the SAM template.
3. `DEPLOYMENT.md:3` gives a newer test count than `:45`; test numbers are dated statements. No tests were rerun by this reviewer.
4. Rendered IAM policies and bootstrap files are owner-review references, explicitly not a full live IAM audit (`sam/IAM_ACCESS.md:5`, `:49`). State live policy inspection as unavailable unless the parent obtains authoritative reads.
5. `.gitignore:18-19` excludes docs and demo-video. The hackathon reports and historical local evidence do not automatically reach a public project/code link; curate approved, redacted submission evidence after implementation approval. This investigation makes no commit or push.
6. No production RTO/RPO, adoption, live weather integration or real yard measurements were established. Four-hour fictional sessions and TTL reduce the need for production-style backups; do not mark missing cross-Region DR or PITR as an automatic high-severity defect for this stated demo.

## Candidate demo story

The strongest interface-connected architectural story is preserving trustworthy approval/recovery while cutting size-dependent read-path write amplification. Show the same bounded journey, same scenario, same authoritative safeguards and same provisioned capacity, before and after a persistence change. Display verified consumed capacity and error/latency outcomes; do not infer an improvement percentage from source alone. A lightweight history-fetch change can support that work, but changing only client navigation should not be presented as the complete database fix.
