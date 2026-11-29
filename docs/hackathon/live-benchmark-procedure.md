# Bounded live DynamoDB capacity benchmark — prepared, not authorized

November 29, 2026. **No live benchmark has run. No DynamoDB data-plane calls were made during this readiness phase.** Previous local results remain modeled evidence. The new harness defaults to plan-only and makes no AWS calls without explicit execution and a private approval file.

November30 clarification: this direct-adapter experiment is **optional relative to deployment/API correctness smoke**. Owner Console evidence now confirms table/TTL/runtime Allow/invoke policy and Basic scanning; payment settlement/current headroom and approvals remain pending. No separate human/CLI data identity is confirmed, so this harness remains blocked without affecting the image-only release route. Application API calls use its existing Lambda service role and do not borrow credentials. Current release images have no ReturnConsumedCapacity logging; API correctness alone is not measured capacity. A measurement-only Lambda wrapper would need a separate approved build/test/release plan before image publication, respecting keep-five retention; it is not implemented or authorized.

## Measurement scope

`sam/live_persistence_probe.py` compares the preserved original store against the frozen candidate using the same existing table, sample fixture, SDK configuration and 22-request API-shaped workflow used in the local comparison. It runs the handlers/adapters in a local process with an approved AWS data-access identity. It does **not** send traffic through API Gateway or execute Lambda, and cannot establish Lambda/API latency or cold-start improvements. Saved, independently valid real solver results are reused; save/approval validation remains enabled.

Every GetItem, Query, PutItem, UpdateItem and TransactWriteItems call receives `ReturnConsumedCapacity='TOTAL'`. Raw server responses supply capacity numbers; transaction arrays are retained as numeric totals, without table identifiers or payloads. Read and write capacity are reported separately, with SDK call latency excluding intentional pacing. Successful workflows include both generation outcomes and normalized response digests; random plan IDs and timestamps differ by design.

The proxy disallows table changes and operations such as CreateTable, DeleteItem and Scan. It permits only the existing SESSION/QUOTA partitions used by the store. No counters are reset, existing sessions enumerated, transactions removed or billing settings changed. New benchmark sessions expire under the existing four-hour TTL/application expiry. Shared session/compute quotas are charged normally. Both versions use the same one-attempt SDK configuration; no automatic workflow replay occurs after a failure.

This direct-adapter method avoids adding measurement features to the frozen production code. It requires owner-approved direct table data access. The verified `drystock-deploy` identity is approved for the control plane; its table data access has **not** been verified or assumed. Do not assume the Lambda runtime role, switch to an unrelated profile, or broaden IAM to run the probe. If no already-approved data identity exists, this experiment remains blocked; an instrumented Lambda release would be a separate decision, not silently substituted.

## Proposed approval ceiling

| Limit | Proposed maximum across both versions |
|---|---:|
| Workflows | 2 per version, 4 fresh sessions total |
| Generations | 8 total |
| API-shaped handler requests | 88 total |
| DynamoDB SDK attempts | 400 total |
| Attempt spacing | At least 2 seconds, aggregate <=0.5 attempts/second |
| Elapsed time | 900 seconds; an already in-flight SDK call may finish afterward |
| Reported capacity-unit ceiling | 6,000 combined for stopping only; publish RU/WU separately |
| SDK retries | One attempt per call; stop on unexpected failure |
| Proposed incremental spend approval | Up to USD0.25, **subject to owner verification**, not authorization |

A call/unit stop ceiling can be crossed by the final in-flight request. Failed or ambiguous calls may not report capacity; their usage is unknown, never counted as zero. These are experiment bounds, not a billing-meter enforcement mechanism or a guarantee of no throttling. The owner must confirm actual table mode/capacity, project plan/spend status, current pricing/transfer implications and that the proposed spend ceiling is sufficient. Fixed provisioned capacity-hour charges remain unchanged by the probe. Current template evidence says5RCU/5WCU; direct table inspection is still denied.

Stop immediately on a mismatch, missing capacity response, 401/409/429/5xx, access denial, throttle, expired lease, budget/time ceiling or unexpected table/configuration. Preserve the partial output; do not rerun a failed POST/workflow or reset shared quotas to complete the experiment. A stopped session/lease expires normally.

## Private approval input

Keep the populated approval file **outside the repository**. Placeholders below are not real identities. Owner approval in chat is required in addition to the file; do not set approved=true before it is given.

```json
{
  "approved": false,
  "profile": "OWNER_APPROVED_EXISTING_DATA_PROFILE",
  "expected_project_id": "OWNER_VERIFIED_PROJECT_ID",
  "expected_role_name": "OWNER_VERIFIED_ASSUMED_ROLE_NAME",
  "region": "ap-south-1",
  "table": "drystock-demo-sessions",
  "project_plan_and_spend_confirmed": false,
  "data_access_identity_approved": false,
  "billing_mode_verified": "PROVISIONED",
  "configuration_verified_utc": "OWNER_SUPPLIED_FRESH_UTC_TIME",
  "expires_utc": "OWNER_SUPPLIED_APPROVAL_EXPIRY_UTC",
  "approved_max_usd": 0.25,
  "limits": {
    "repeats_per_version": 2,
    "max_dynamodb_calls": 400,
    "max_seconds": 900,
    "max_reported_units": 6000,
    "spacing_seconds": 2
  }
}
```

The harness checks identity/project, fixed region/table, approval expiry, configuration evidence newer than one hour and preserved source/fixture hashes before the first DynamoDB call. Invalid approval fails closed even under Python optimization. It checks the configured assumed-role name; it does not test permissions by writing to arbitrary data.

## Commands and evidence

Safe now; both commands make zero AWS calls:

```powershell
rtk proxy .venv/Scripts/python.exe sam/live_persistence_probe.py
rtk proxy .venv/Scripts/python.exe sam/live_persistence_probe.py --self-test
rtk proxy .venv/Scripts/python.exe -m pytest -q sam/tests/test_live_persistence_probe.py
```

**Only after separate live-write/cost approval**, with private absolute paths supplied by the owner:

```powershell
rtk proxy .venv/Scripts/python.exe sam/live_persistence_probe.py --execute --approval <PRIVATE_APPROVAL_JSON> --output <PRIVATE_RAW_RESULTS_JSON>
```

The approved output should be reviewed/redacted before publication. Report actual WU and RU per successful equal workflow, every attempted operation, observed errors/unknown failed-attempt capacity, source/fixture/SDK versions and pacing. Small sample counts support descriptive comparisons, not a production p95 or universal reliability claim. Capture table/SDK metadata through an approved read path; do not add extra probe reads without counting them.

Local harness tests use explicitly fake capacity responses and Moto only to check injection, transaction response parsing, stop guards, default/unauthorized zero-call behavior and equivalent complete workflows. Their values are not AWS measurements. All15readiness-tool tests, including image-change review tests, pass; see [release-tool-tests.txt](evidence/readiness/release-tool-tests.txt).
