# Essential owner confirmations and minimal release sequence

Latest checkpoint: **Phase B passed.** Compatibility is deployed/healthy and the legacy workflow independently validated; candidate change set `drystock-candidate-20261129t192620z` is verified/AVAILABLE, not executed. Remaining combined smoke:1session/1computation/19requests. [Phase B results](release-phase-b.md). No further owner configuration inspection is requested; the next decision is exact Phase C execution/smoke approval. Manual rollback still needs explicit authority.

November30,2026 IST. Owner infrastructure confirmations accepted; application feature scope remains frozen. **Phase A publication/preparation was explicitly approved and is now complete; deployment execution remains unapproved.** Deadline: December1,2026 02:30IST.

Current status supersedes the older prerequisite list below: owner confirms balanceINR0/payments due0, November estimatedUSD0.02Pending/no credits, no runtime boundary andUSD0.50incremental release/smoke approval. Exactly2images published, inventory5/all originals retained. Compatibility change set `drystock-compat-20261129t192620z` passed image-only review and is AVAILABLE, **not executed**. [Phase A evidence](release-phase-a.md). No further owner billing/role inspection is requested before the exact Phase B execution decision.

## Accepted evidence — do not repeat these checks

The [owner confirmation](evidence/release-prerequisites/owner-confirmation-20261130.json) records regular AWS Management Console observations, not agent API verification. AWS Settings shows zero projects; use the **existing regular AWS account**. Do not create a project, switch accounts or alter billing to accommodate the earlier AWS Settings instructions.

| Area | Owner-confirmed state |
|---|---|
| Region/CloudFormation | Mumbai/ap-south-1; application UPDATE_COMPLETE, bootstrap CREATE_COMPLETE; original9application resources registered |
| Table | ACTIVE; pk/sk String; PROVISIONED5RCU/5WCU; autoscaling off; warm throughput5/5 |
| Expiry/security/recovery | TTL enabled on expiresAt; AWS-owned encryption; no active table resource policy; PITR/deletion protection off, preserved |
| Table count/class | Reported item count0; table class not explicitly verified. Count0does not prove no sessions/quota usage. |
| Runtime | Existing DryStockRuntime policy permits scoped GetItem/PutItem/UpdateItem/Query and application-log writes; Lambda service trust; boundary unverified |
| Invocation | API Gateway invoke policy restricted to the existing API and /api/* |
| ECR | Basic scanning; Enhanced disabled; registry all-repository scan-on-push unchecked; immutable tags/AES256 previously verified; keep5images, any tag status |
| Billing | Owner paid the outstanding amount; settlement/current charges/credits/headroom remain unverified |

Earlier repository-level scanOnPush=true and the owner's unchecked registry-wide scan checkbox are separate observations; do not change either setting. Basic scanning does not imply Inspector Enhanced charges. [AWS scanning comparison](https://docs.aws.amazon.com/securityhub/latest/userguide/inspector-controls.html).

## Essential remaining owner actions

1. **Payment and cost headroom:** open regular **AWS Billing and Cost Management > Payments**. Record the exact payment/transaction status, whether the past-due invoice has cleared, and any account restriction. Then **Bills > current month**: record charges, currency and refresh time. Check **Credits** or **Bills > Savings** for applicable credit balance/expiry. Report any existing budget/limit, or none. Do not change payment settings, limits, plan or enable new billing features. Paying an invoice is not evidence that settlement is complete or that new spending is unlimited. [Payments](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/view-payment-info.html), [Bills](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/getting-viewing-bill.html).
2. **One runtime permission detail:** IAM > Roles > drystock-demo-runtime > Permissions > Permissions boundary. Report None, or whether the existing boundary allows the four already-confirmed table actions. Do not edit it or repeat the full policy export. Alternatively, explicitly approved bounded API smoke can verify the existing runtime's effective access; failure stops the release.
3. **Explicit cloud authorization:** provide incremental cost ceilings and approval for the named phase below. Infrastructure inspection and this checklist do not authorize any push, change set or API session write.

Table class can be recorded with a quick Overview glance if convenient; it is not a reason to repeat the architecture review or block an image-only update that preserves the table. Public-evidence curation remains a submission/publication decision, not a new infrastructure-change requirement. Keep new raw identifiers and policy evidence private.

## ECR rollback retention — essential read-only check completed

Fresh DescribeImages through drystock-deploy returned **3images**, with complete pagination. The latest matches the last verified live image digest. Exactly2new unique release images produce **5total**. Under the owner's sole keep-five/any-tag count rule, the original images remain ranks3/4/5; new candidate/compatibility remain ranks1/2. No image becomes expiration-eligible in this projection.

This assumes no competing pushes, additional manifest/attestation images or other rules. Use the existing single-architecture images built without provenance attestations. Freeze unrelated pushes; inventory again at the actual approved push boundary. Verify the count/digests after publishing. Stop on unexpected inventory or retention; do not delete images or edit lifecycle policy. Immutable tags do not exempt an image from lifecycle expiration. [AWS count-rule ordering](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html), [inventory](evidence/release-prerequisites/ecr-retention-inventory.json).

## Minimal-cost deployment and API correctness route

1. **Approval A, publication/preparation only:** after payment/headroom and runtime access are confirmed, approve the existing drystock-deploy identity to publish exactly2tested images into the existing repository and prepare one compatibility UPDATE change set. State the incremental cost ceiling. No new repository, project or other resource; no rebuild or frontend release. Pin returned ECR digests and verify unchanged9resource identities and the image-only processed-template diff with sam/verify_image_changeset.py. Execution is not included.
2. **Approval B, compatibility execution:** approve the exact reviewed change-set name/digest and bounded smoke writes. Execute, verify status/digest, preserve the compatibility image as the post-v2 rollback target, and allow40seconds for old invocations/leases to drain. Create fresh sessionA under compatibility, generate/approve/complete, and read state/history. Keep its capability token private for the next stage.
3. **Candidate preparation and Approval C:** prepare/review an image-only candidate UPDATE change set with no extra image push. Obtain execution approval for the exact change set and compatible rollback authority. Execute and verify digest/status/unchanged resources. Reload sessionA, then create sessionB and generate/approve/complete under v2; read state/history for both to verify isolation and legacy compatibility. Creation modes are established by verified image configuration/factory and absence of a Lambda override; API responses intentionally do not expose storage schema markers.
4. **Smoke ceiling proposed for explicit approval:** at most2fresh sessions,2computations and30API requests across both stages, serial and paced at least2seconds apart, with at most10minutes of active smoke time excluding CloudFormation waits. Count health/read requests too. One intended sequence fits25requests; no automatic replay/warm-up loops. Stop on any failed correctness, permission, cold-init, latency/cost or infrastructure gate. Existing quotas still apply.
5. **Rollback:** only under explicit rollback authority, prepare/review/execute the compatibility digest again if a candidate gate fails. It continues to understand existing v2 sessions while creating v1. Never revert to the pre-v2 binary after v2 issuance. No session/table deletion, quota reset, IAM update or billing-mode change.

See the detailed [release runbook](compatibility-release-runbook.md). The old Deploy-Cloud.ps1 PrepareOnly path pushes/builds, and its execute path also releases the frontend; do not run it unchanged for this backend-only route.

Existing Mumbai ECR storage pricing supports the previously calculated roughlyUSD0.057/full-month two-image storage planning proxy, not a total-cost cap or actual bill. Basic scanning is owner-confirmed. Lambda/API/logging smoke, stored test data, transfer, taxes and current account activity remain separate. Provisioned capacity-hours stay unchanged. Owner must approve a release/smoke ceiling; no free credits or unlimited spending are assumed.

## Actual capacity measurement is a separate gate

**Deployment/API smoke does not require a human DynamoDB data identity.** The deployed application uses its existing Lambda execution role; no credentials are borrowed. API smoke establishes behavior and validity, not actual ReturnConsumedCapacity units.

The prepared direct-adapter harness is optional relative to deployment. Running it still requires an existing owner-approved human/CLI identity with the four table actions, separate write/cost approval, and the private approval file. None is confirmed. Existing proposed ceiling remains4sessions/8generations/88handler-shaped requests/400DynamoDB attempts/15minutes/2seconds between attempts and a proposedUSD0.25incremental budget, subject to confirmation. [Procedure](live-benchmark-procedure.md).

If real ReturnConsumedCapacity is mandatory without such a data identity, a separately approved measurement-only Lambda image wrapper could collect numeric capacity using the existing service role. The currently tested images do not contain that instrumentation. That alternative requires a new limited build/test approval and a revised release plan **before publishing**; do not add extra images after using all5retention slots or silently add telemetry/features. It is not implemented or authorized. No exact per-workflow capacity claim may be inferred from API success or shared CloudWatch table aggregates.

## Compact reply needed

```text
Past-due payment status/account restrictions:
Current-month charges + currency; credit balance/expiry; refresh time:
Available incremental spending headroom; existing limit/budget or none:
Runtime permissions boundary: None / permits existing four table actions / unknown:
Release image publication/change-set preparation ceiling and Approval A:
Later smoke ceiling/rollback authority: pending or explicitly approved:
Capacity route: direct-adapter identity available / unavailable / request telemetry-plan review:
```

No approval is inferred from supplying factual values. Exact compatibility/candidate execution approvals follow their concrete change-set inspections. Keep actual AWS capacity results unclaimed until measured.
