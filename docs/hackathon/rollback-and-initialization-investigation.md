# Compatibility rollback and initialization investigation

November 30, 2026 IST. **The compatibility image rollback succeeded; its single health check returned HTTP 503. Healthy service recovery is not demonstrated.** All API traffic is stopped. No further rollback, candidate deployment, image publication, application correction or configuration change was performed.

## Verified rollback

Owner-approved change set `drystock-rollback-20261130t063341z` passed the existing strict verifier immediately before execution. The processed template differed only at the Lambda image URI. SAM's listed API Body reevaluation had identical processed content; there were no resource additions, removals, replacements, capacity/configuration changes, IAM resource/property changes or frontend changes. Stack parameters and execution/runtime roles were unchanged.

At **12:04:50 IST**, CloudFormation was `UPDATE_COMPLETE`, execution `EXECUTE_COMPLETE`, and Lambda `Active` / `Successful` on the compatibility digest. All **nine registered physical resource identities** matched the original inventory. Memory remained 2048 MB, timeout 30 seconds and architecture x86_64. The processed template matched the earlier verified compatibility template exactly.

Both release images and all three originals remain in the existing immutable repository:

- Compatibility: `sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1`.
- Candidate: `sha256:841e73ea3325b0dde292590d7cf6b3510c58a6d6436c543c14c83ab66fdeedaf`.

IAM verification establishes **no permission change by this release** from the strict template comparison and unchanged role references. Existing owner-confirmed runtime grants remain the policy evidence; a fresh direct effective-permissions/policy audit was not performed. No IAM mutation was attempted.

After the drain interval, the one authorized health request at **12:05:53 IST** returned **503 in 30,506.74 ms**. No retry, session creation or computation followed. Combined Phase B/C/recovery usage is **13/30 requests, 1/2 fresh sessions and 1/2 computations**. The remaining numerical allowance is not authorization to resume after failure. The original legacy session was not extended or revalidated.

The existing **USD 0.217193** projection remains within the **USD 0.50** operational ceiling: it already covers all 30 allowed requests and both published images. No additional image storage, provisioned concurrency or capacity was introduced. Actual charges were not refreshed; existing recurring charges are excluded. There is no actual DynamoDB consumed-capacity measurement or live write-saving claim.

## Evidence and confidence

| Evidence | Observation | What it establishes |
|---|---|---|
| Saved pre-release diagnostic tail, November 29, 20:47:28 IST | Original deployment: `INIT_REPORT Init Duration: 10000.08 ms`, `Status: timeout`; later duration 15,221.37 ms | Initialization timeouts existed before either release. Historical bounded evidence, not a complete incidence count. |
| Candidate request window | Init timeout 10,000.04 ms; later report duration 24,959.95 ms; maximum memory 171 MB | Same-window initialization failure; not exact gateway/request correlation. |
| Compatibility rollback request window | Init timeout 10,000.40 ms; later report duration 23,822.10 ms; maximum memory 170 MB | Both new images exhibit the symptom. No application messages occurred in this fully paginated window. |
| Source comparison against original commit `fbdaa3825426b9a8ce4b941c8a0ea4e66dff1adc` | Engine/optimizer Git blobs identical; handler import prefix unchanged | The eager solver import chain predates persistence optimization. |
| Existing local image inspection | Filesystem layers identical; entrypoint/command identical; only configuration difference is `DRYSTOCK_SESSION_SCHEMA=1` | A candidate-specific persistence execution path cannot explain the shared health-import behavior. |

**High confidence:** this is a pre-existing initialization problem, not a failure unique to the candidate. This does not prove that all aspects of the two releases have identical cold-start behavior. **Root cause remains unproven:** no in-AWS per-module profile or exact gateway-to-Lambda correlation was captured. The API stage has no access-log configuration. The logs show successful START/END after initialization retries rather than proving a 30-second handler execution timeout or memory exhaustion.

Lambda's documented on-demand initialization phase has a 10-second limit and can retry during the first invocation using the function timeout. That mechanism is consistent with these records, but does not identify the slow module or conclusively explain the gateway's 503. [AWS execution-environment lifecycle](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html).

## Source and local measurements

The deployed handler is `app.cloud_handler.handler`, configured by `sam/Cloud.Dockerfile:7`. Imports occur before routing:

- `backend/app/cloud_handler.py:9-10` imports DynamoStore and engine.
- `backend/app/dynamo.py:14` also imports engine's independent validator; `backend/app/scenario_input.py:5` imports engine validation.
- `backend/app/engine.py:9` imports optimizer; `backend/app/optimizer.py:2` eagerly imports `ortools.sat.python.cp_model`, which brings NumPy, pandas and native helpers into the health startup path.
- Health returns at `backend/app/cloud_handler.py:84-86`, before `get_store()`. The store/client is created lazily at lines 34-42. Local health left `_store` unset, so the test performed no database access or solver work.

Existing exact images were measured locally, without rebuilding: six fresh containers in alternating order, 1 CPU limit / 2 GiB memory, network disabled, read-only filesystem, no host mounts or credentials. Three uninstrumented imports per image:

| Image | Median module import ms | Range ms |
|---|---:|---:|
| Candidate | 704.99 | 702.85–1,312.10 |
| Compatibility | 693.91 | 689.44–701.25 |

Every direct local health call returned 200 in **0.025–0.084 ms after import**; all imported CP-SAT, NumPy and pandas. These are Python process measurements, excluding Docker startup and the AWS runtime. Host filesystem caches were uncontrolled; the first candidate sample was slower, so no significant candidate/compatibility latency difference is claimed.

One separate `-X importtime` profile per image attributes **497.88 / 473.84 ms** cumulatively to `cp_model`, versus **746.69 / 722.43 ms** for the full handler module. Boto3 contributes about **154 ms** in each profile. Cumulative times overlap and must not be added together. These instrumented timings are separate from the uninstrumented medians.

The local measurements identify avoidable eager imports but **do not reproduce the 10–25 second AWS initialization delays**. Image page loading, runtime initialization and AWS execution-environment effects remain possible contributors, without evidence selecting among them. Previously successful local runtime-emulator tests and the Phase B workflow were reused; no regression suite or persistence benchmark was repeated.

## Smallest corrective candidate — approval required

Move the `cp_model` import from `backend/app/optimizer.py:2` to the start of `optimize()` at line 8. This is the smallest source-level change supported by the import profile: it would defer the heavy solver dependency until optimization, while retaining independent validation and every persistence/transaction/lease protection. Do not remove output validation, suppress native-library import failures or alter health response semantics to hide failures.

This is **a proposed corrective experiment, not a proven AWS repair**, and has not been implemented. It shifts import cost into the first computation; that computation must still fit the existing timeout, lease and remaining-time checks. Before any new image/release approval, compare import profiles, exercise cold first computation and result validation locally, and retain the safe compatibility path. A single warm health success would not establish cold-start reliability. No memory/timeout increase, provisioned concurrency, IAM change or new service is justified by these measurements alone.

## Reproduction and preserved evidence

[Sanitized release summary](evidence/release-rollback/verified-summary.json), [request ledger](evidence/release-rollback/smoke-ledger.json), [AWS/historical/source attribution](evidence/release-rollback/investigation-summary.json), [raw local measurements](evidence/release-rollback/local-init-results.json), and both [candidate](evidence/release-rollback/importtime-candidate.txt) / [compatibility](evidence/release-rollback/importtime-compat.txt) import profiles are saved. Private raw responses/templates retain identifiers outside the repository; public summaries contain their hashes. Earlier Phase C and official AWS review evidence are preserved unchanged.

Replay a single local measurement using the existing image only:

```powershell
rtk proxy python docs/hackathon/evidence/release-rollback/reproduce-local-init.py candidate
rtk proxy python docs/hackathon/evidence/release-rollback/reproduce-local-init.py compat
rtk proxy python docs/hackathon/evidence/release-rollback/reproduce-local-init.py candidate --instrument
```

The recorded uninstrumented order was candidate, compat, compat, candidate, candidate, compat; then one instrumented run each. Replays require those existing local images and do not pull, publish, invoke AWS or execute the solver. No application source was changed, committed or pushed during recovery.
