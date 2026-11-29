# Owner confirmations before the final AWS release

November30,2026 IST. Current committed readiness:`5fc0b25`. Application scope remains frozen. No new builds, application changes, deployments, image pushes, change sets, table data calls, paid Cost Explorer queries, IAM changes or billing changes were performed in this prerequisite pass. Submission deadline remains December1,2026 02:30IST; reserve the final four hours for submission.

## What is already established

- Existing images and target-runtime tests remain valid; no rebuild/rebenchmark is needed just to collect owner evidence.
- `drystock-deploy` is the verified deployment identity. Its related source role also authenticates to the expected project. The deployment identity is not thereby a verified table-data identity.
- Earlier direct table/API-policy/plan reads were denied. New read-only inspection of drystock-source also denied IAM simulation and inline/attached-policy listing, plus Free Tier plan state. No data-plane permission probes were attempted and no IAM changes were made.
- Existing ECR repository metadata is verified: immutable tags, AES256 encryption and repository scanOnPush=true. Registry scanning type and lifecycle-policy reads are denied. Those settings affect cost and compatible-image retention and need owner confirmation.
- Current project charges, credits and spend-limit headroom remain **UNVERIFIED**. No actual ReturnConsumedCapacity measurements exist yet.

## 1. Select the correct project and record billing evidence

1. Sign in to [AWS Settings](https://settings.aws.com/) with the existing project owner access. Choose **View all projects**, select DryStock, then **Overview > Additional Info > Region**. Confirm **ap-south-1 (Mumbai)**.
2. Open **Billing** in the main navigation. Under **Cost by project**, find DryStock. Record the displayed billing period, month-to-date charges, currency, forecast, credit balance and refresh/as-of time. Do not include other projects' billing information.
3. Record whether this project is on the **Paid Plan or Free Plan**. If Free, also record remaining credits and expiry. Do not upgrade or change the plan.
4. Record the existing monthly spend limit and current spend against it, or explicitly say that no spend limit is configured. Record any paused/limit-warning state. Do not create, raise, disable or edit a limit.
5. If a service breakdown is needed, choose **Inspect costs > View** for this project. View only; do not enable Cost Explorer features, hourly data, budgets, exports or paid reports. If the view is unavailable, record that limitation.

AWS documents these [billing paths](https://docs.aws.amazon.com/accounts/latest/reference/view-billing-information.html) and notes that billing views refresh at least daily, so reported headroom is not real-time. [Spend limits](https://docs.aws.amazon.com/cost-management/latest/userguide/bcm-lite-use-budget.html) are distinct from budget alerts and can pause project resources. Confirm enough headroom for existing activity plus any separately approved release/benchmark; no limit change is part of this task.

## 2. Read the table configuration without accessing items

1. In the AWS Management Console, select **Asia Pacific (Mumbai), ap-south-1**.
2. Search for **DynamoDB**, open **Tables**, and select **drystock-demo-sessions**.
3. On the table's **Overview/general information**, record: status, partition key/type, sort key/type, table class and capacity mode. Expected baseline: **ACTIVE; pk String; sk String; Standard; PROVISIONED**. An unexpected value is a stop gate, not permission to fix it.
4. View the read/write capacity summary or **Capacity** section available in your console version. Record current RCU/WCU and whether autoscaling is enabled, including min/max/target values if shown. Expected template baseline is **5RCU/5WCU**. Do not choose Edit, Update table, change mode or enable autoscaling.
5. Open **Additional settings > Time to Live (TTL)**. Record **status ENABLED** and the exact, case-sensitive attribute **expiresAt**. If the UI offers Turn on, report it as disabled; do not click it. Do not run TTL preview or Explore items.
6. Record existing encryption type and recovery/PITR status from the settings/Backups view if available. Do not enable encryption changes, backups or PITR.

TTL location and case sensitivity are documented in [AWS's TTL guide](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/time-to-live-ttl-how-to.html). We only need configuration evidence, not rows, tokens, scans or sample customer data.

## 3. Inspect the Lambda runtime and invocation policies

1. Open **Lambda > Functions > drystock-demo-api > Configuration > Permissions**.
2. Under **Execution role**, follow the existing role link (expected role name **drystock-demo-runtime**). Do not edit or replace it.
3. In IAM, open its **Permissions** tab. Expand each inline/managed policy and view **JSON**; record the active/default managed-policy version where applicable. Inspect all relevant statements, conditions, explicit denies and any permissions boundary.
4. Confirm that the existing role permits **dynamodb:GetItem, PutItem, UpdateItem and Query** on the exact existing session table in this project/Region. The final store's transactions use underlying PutItem/UpdateItem permissions; no extra IAM action named TransactWriteItems is required. Source/reference policies are not proof of today's grants.
5. Open **Trust relationships** and record the existing trusted service/principals. A role trusted only by lambda.amazonaws.com is a Lambda identity, not a role to borrow for a human/CLI benchmark. Do not add a principal or change trust.
6. Back in Lambda **Configuration > Permissions**, inspect the **resource-based policy statements**. Confirm API Gateway may invoke this function from the existing DryStock API. If needed, open **API Gateway > the existing HTTP API > Integrations/Routes/Stages** and record the Lambda integration target, payload format2.0 and current route/stage limits. Do not edit routes, permissions or stages.

Read-only policy navigation is described in [AWS policy summaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_view-policy-summary.html). Keep raw policy documents/ARNs privately outside the repository; share only the relevant redacted action/resource/condition evidence or its private local path. Never share credentials, bearer tokens or signed URLs.

## 4. Identify an existing authorized human/CLI data identity

1. Identify the **existing** owner-approved federated/SSO/role identity you already use to access this project's DynamoDB data. The Console identity shown in the top-right menu is a starting point; viewing the table alone does not prove write permission.
2. In IAM, inspect that identity's existing policies/boundary/role trust and applicable resource-policy or organization restrictions. Confirm the same four table actions above, including QUOTA and SESSION keys if conditions constrain partition keys. Do not attach a policy, create a role/key or alter trust.
3. If already allowed to use the IAM Policy Simulator, simulate those four actions against this one table resource and record each decision/missing context. This does not write table data. Simulation is supporting evidence, not a guarantee against every session, resource-policy or organization restriction.
4. Provide the **existing local profile alias** and role name, or an approved existing federation login route. Keep session material local in the normal credential provider. We will verify project/role identity before the first approved table call.
5. If no already-authorized human/CLI identity exists, explicitly report **none available**. The direct-adapter benchmark is blocked under the no-IAM-change constraint. Do not change runtime trust, obtain the Lambda role's credentials, use an unrelated project, or create broader permissions to satisfy it.

Currently verified outcome: deployment access exists; **no human/CLI table-data identity has yet been verified**. Authentication success and inability to read IAM policies establish neither a data grant nor a data denial. We will stop on any actual access denial once a separately approved probe begins.

## 5. Check ECR cost and rollback-retention settings

1. Open **ECR > Private registry > Settings > Scanning** (or the registry scanning configuration shown by your console version). Record whether the existing registry uses **Basic** or **Enhanced** scanning and the rule covering drystock-demo. Do not change it. Enhanced scanning can add Amazon Inspector charges; repository scanOnPush alone does not establish the registry scan type.
2. Open **Private repositories > drystock-demo > Lifecycle policy**. Record its existing rules and whether they would expire either newly tagged compatibility/candidate image during the release/rollback period. Do not create/edit/delete lifecycle rules or images.
3. Confirm the already-verified **immutable** tags and **AES256** encryption. The release uses distinct new tags and registry-returned manifest digests; no mutable rollback tag or new repository is needed.

The [Mumbai public AWS price list](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonECR/20261127152812/ap-south-1/index.json), published November27, confirms standard private image storage at **USD0.10/GB-month**. The existing local images report285,934,140 and285,934,312bytes. Counting both logical image sizes independently gives a planning proxy of **USD0.05719/full month** before compression/shared-layer reuse. This is a conservative proxy, not an invoice, strict upper bound or total release budget. Existing registry layers, scanning, logs, smoke execution, transfer, tax and credits affect actual cost. ECR inbound transfer and ECR-to-Lambda transfer in the same Region are free according to [AWS ECR pricing](https://aws.amazon.com/ecr/pricing/).

If the table remains fixed provisioned capacity without scaling, reducing consumed units does not reduce its capacity-hour charge; the benchmark does not change provisioned settings. See [AWS DynamoDB pricing](https://aws.amazon.com/dynamodb/pricing/). Incremental test data storage/network traffic can still have charges. No free-tier/credit coverage is assumed.

## 6. Return one compact confirmation

Send these factual fields with their observation time; keep raw identifiers/policies in a private local folder such as `%LOCALAPPDATA%/DryStock/owner-evidence`:

```text
Region:
Plan; credit balance/expiry:
Billing period; currency; current charges; forecast; refresh time:
Spend limit (or none); reported remaining headroom; paused/warning state:
Table status; pk/type; sk/type; table class; capacity mode; RCU/WCU; autoscaling:
TTL status and attribute; encryption; PITR:
Runtime role four table actions + conditions/boundary/trust verified:
Existing benchmark data profile/role (or none available):
API integration/invoke-policy check:
ECR scanning type/rule; lifecycle compatibility retention:
Confidential public-evidence curation decision:
Private evidence folder/path, if used:
```

## 7. Approvals remain separate from factual confirmation

- **A — image publication/preparation:** approve publishing the two tested images to the existing repository and preparing the compatibility UPDATE change set, with an explicit incremental cost ceiling. No deployment execution yet. Even PrepareOnly is a cloud mutation and remains unapproved.
- **B — compatibility release:** after the exact processed-template/change-set review, approve its execution, bounded smoke traffic and candidate change-set preparation. Preserve the verified compatibility digest as rollback.
- **C — candidate/rollback:** approve the exact candidate change set after compatibility succeeds, plus bounded v1/v2 smoke and explicit compatible rollback authority. No old-image rollback after v2 issuance.
- **D — actual capacity experiment:** independently approve the existing data identity, private approval file and cost ceiling. Proposed existing bounds remain4fresh sessions/8generations/88handler requests/400DynamoDB attempts/15minutes/at least2seconds per attempt/6,000reported combined units; proposed incremental spend limit USD0.25 requires owner cost confirmation. This direct-adapter experiment measures actual DynamoDB capacity, not Lambda/API latency.

Smoke traffic needs its own explicit allowance beyond the4benchmark sessions. Suggested allowance for review is at most2fresh smoke sessions,4computations and60API requests across both releases; count it separately and stop on first failure. This is a proposal, not authorization. Current project headroom and total incremental release/smoke/benchmark cost ceilings must be approved before any write/publication.

The [compatibility runbook](compatibility-release-runbook.md) and [live capacity procedure](live-benchmark-procedure.md) remain authoritative for execution. No image push/change set/deployment/table write will occur while a prerequisite or approval remains unresolved. No live capacity benefit will be claimed until server-reported results are collected.
