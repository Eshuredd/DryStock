# Compatibility-first release and rollback — preparation only

November 29, 2026. Frozen application commit:`618b3e2f8aebc71840aaa6feb2dc0376ba66f6d7`. **No AWS release, image push, change-set creation/execution, IAM change or billing change is authorized or performed.** This runbook targets the existing DryStock stack/table/API in ap-south-1. No frontend release is needed for the persistence change.

## Validated local artifacts

| Image | Local image identifier | Creation mode | Reads |
|---|---|---|---|
| drystock-persistence:compat | sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1 | v1, baked environment flag1 | v1/v2 |
| drystock-persistence:candidate | sha256:841e73ea3325b0dde292590d7cf6b3510c58a6d6436c543c14c83ab66fdeedaf | v2 by default | v1/v2 |

These are **local identifiers**, not claimed ECR deployment digests. Record the registry-returned single-image manifest digest after an approved push. Pin every subsequent template/rollback artifact to that digest, never a mutable latest tag.

Both images are Linux/amd64, Python3.12.15, with boto3 1.43.111, Pydantic2.14.0 and OR-Tools9.15.6755. App source hashes match the frozen implementation. Both pass health through the actual Lambda runtime emulator with networking disabled. Each passes184backend tests/13legacy-only skips. Explicit factory tests confirm compat creates v1, candidate creates v2, and both images generate/approve/complete/reset and hydrate both stored formats. [Evidence](evidence/readiness/manifest.json).

## Verified identity and remaining permissions

The existing release script explicitly permits only `drystock-deploy`. Local configured chain:`drystock-operator -> drystock-source -> drystock-deploy`; STS verified the final expected assumed role. Do not use the unrelated profile. AWS MCP currently authenticates the separate dry-stock/operator connection; targeted CLI reads were used because that connection cannot select the approved deployment profile.

The deployment role currently reads Lambda function/configuration, named-stack status/template and recent function logs. It is denied lambda:GetPolicy, apigateway:GET on integrations, dynamodb:DescribeTable and freetier:GetAccountPlanState. Original processed stack template currently declares5RCU/5WCU and enabled expiresAt TTL. Direct resource drift and actual runtime policy remain unverified.

Owner can provide recent console/read-only exports instead of changing IAM: DescribeTable/DescribeTimeToLive (and recovery settings), GetPolicy, HTTP integration/routes/stage and runtime policy evidence. Also confirm the selected Region in AWS Settings > View all projects > Overview > Additional Info > Region and paid-plan/spend status in AWS Settings > Billing. No permission expansion is requested automatically.

Future image publication/change-set preparation uses existing scoped capabilities: ECR authorization plus layer upload/check/PutImage/DescribeImages on the existing repository; CloudFormation CreateChangeSet/DescribeChangeSet/GetTemplate/DescribeStacks/ListStackResources on the existing stack; PassRole only for the existing execution roles where required. Execution uses ExecuteChangeSet/stack wait/event reads; the existing CloudFormation service role performs the function code update. These are required actions/reference-policy expectations, **not mutation-tested grants**. No CreateStack/DeleteStack, role/policy editing, billing, table update, S3 frontend upload or CloudFront invalidation is part of this release scope.

## Approval A: publish images and prepare a concrete compatibility change set

1. Resolve the public-evidence curation decision and obtain missing current configuration/policy evidence. Confirm the live Lambda environment does not override DRYSTOCK_SESSION_SCHEMA. The current GetFunction read shows only DRYSTOCK_TABLE and DRYSTOCK_ORIGIN, so no schema override is present today.
2. Approve image publication and change-set preparation separately from execution, with the existing repository/stack/service role/Region fixed and an owner-approved cost ceiling. Even PrepareOnly in the old deploy script pushes artifacts and creates a change set; it is not a read-only action.
3. Publish the **already-tested** local compat and candidate images to distinct release tags in the existing ECR repository. Do not create a repository. Keep authorization tokens in the CLI-to-Docker password pipe; never save or echo them. Record and inspect the resulting single-architecture manifest digests and source hashes.
4. Make a private copy of the unchanged SAM template with only CloudFunction.Properties.ImageUri set to the compatibility registry URI@digest. Preserve parameters, role, tags, API/table properties and all other resources. No need to rebuild application code or change SAM/Docker metadata. Submit an UPDATE change set on the existing stack with UsePreviousValue parameters and its existing CloudFormation service role. Do not execute it.
5. Save current and proposed **Processed** templates and DescribeChangeSet JSON privately. The local verifier below must pass. Also inspect the diff/resource identities manually and obtain explicit approval of the exact compatibility change-set name/digest.

```powershell
rtk proxy .venv/Scripts/python.exe sam/verify_image_changeset.py --before <CURRENT_PROCESSED_JSON> --after <PROPOSED_PROCESSED_JSON> --changeset <DESCRIBE_CHANGESET_JSON> --expected-digest <ECR_COMPAT_MANIFEST_DIGEST>
```

The verifier makes zero AWS calls. It rejects any processed-template difference outside the exact function image URI, another ECR repository, additions/removals/replacements, unrelated resources or recreation. The unchanged SAM API Body dependency may be reevaluated only while its processed content remains identical. No infrastructure guard is weakened to make a change pass.

## Approval B: execute compatibility, then prepare candidate

6. Execute only the reviewed compatibility change set. Verify UPDATE_COMPLETE, function LastUpdateStatusSuccessful and the exact resolved compatibility digest. Compare physical resource identifiers before/after and confirm unchanged table keys/TTL/capacity/IAM/API configuration. Stop on drift or error.
7. Allow at least40seconds after update completion for the old30-second invocations/35-second leases to drain before enabling v2 creation. This is a conservative procedure, not a measured rollback RTO. Verify one separately approved new session uses v1 and that existing legacy sessions continue without reset/migration. Account for these smoke sessions/computes in the owner's overall cloud traffic/cost approval.
8. Prepare a candidate UPDATE change set using its exact registry digest and otherwise identical template/parameters. Run the same offline verifier and inspect it. Preserve the compatibility digest/template as the only post-v2 rollback target. Obtain explicit candidate execution approval; do not automatically execute the next phase.

## Approval C: candidate release and compatible rollback authority

9. Execute only the approved candidate change set. Verify digest/status/resource preservation and perform a separately bounded new-v2 plus existing-v1 workflow/authority smoke. Do not enumerate or migrate other sessions. The unchanged API contracts/frontend reconciliation remain authoritative; never replay an ambiguous POST automatically.
10. On integrity/expiry/quota/hydration failures, unexpected errors, unacceptable live read/latency overhead, wrong digest/configuration or resource drift: stop smoke/bench traffic. Under explicitly granted rollback authority, prepare/review/execute a code-only change set returning to the **compatibility digest**. It creates v1 while continuing to read/write already-issued v2 sessions. Otherwise request the owner's rollback execution approval before mutation.
11. Do not roll back to the original pre-v2 image after v2 issuance. Keep compatible readers for ordinary four-hour session expiry; do not delete sessions or replenish quotas. A rollback change set may need creation after candidate execution, so retain the already-rendered compatibility template and approved procedure; do not claim an executable no-op rollback change set exists in advance.

## Existing script caveat

`sam/Deploy-Cloud.ps1 -Provision -PrepareOnly` builds the default candidate and pushes/packages it; it does not select the tested compatibility wrapper. Its execute path also uploads the frontend and invalidates CloudFront after backend mutation. **Do not invoke it unchanged for this staged backend-only release.** Reuse its existing identity/resource restrictions and strict image-only review concept through the offline verifier/manual reviewed change-set path above. The original script and application remain unchanged.

Before any approved execution, write the exact private CLI argument files from verified live values, retain prior/proposed templates and registry digests, and log the approved change-set identifier. No identifier/endpoint/role ARN needs publication. Live ReturnConsumedCapacity work has a separate [approval and bounded harness](live-benchmark-procedure.md); successful release does not authorize it automatically.
