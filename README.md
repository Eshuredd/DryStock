# DryStock

**Weather-aware yard scheduling, with a deployed AWS persistence improvement verified for “Let the Agent Review You.”**

DryStock helps a recycling-yard operator decide which material lots to cover or relocate before rain, using limited workers, forklifts, tarps and covered storage. It generates a feasible schedule, compares three greedy strategies, requires approval before completion, and preserves completed work when conditions change.

The yard, weather, prices and loss estimates are fictional. DryStock is a working planning/workflow demonstration, with independent validation; its objective values are not measured customer savings.

**Final checkpoint — November 30, 2026:** candidate deployed; legacy continuation and one fresh v2 workflow passed; all nine existing AWS resource identities preserved. Development and cloud testing are frozen for this hackathon.

[Hackathon write-up](docs/hackathon/submission/write-up.md) · [Curated public evidence](docs/hackathon/submission/public-evidence/README.md) · [Reproduction](docs/hackathon/submission/public-evidence/reproduction.md) · [Submission content](docs/hackathon/submission/builder-center-submission.md)

## The application

1. Use the supplied yard or enter a bounded custom scenario.
2. Generate a CP-SAT plan and compare highest-value, highest-loss and benefit-per-worker-minute baselines.
3. Review validation, approve the draft and attest a scheduled task as completed.
4. Change the deadline or available resources and replan while retaining completed work.
5. Reconcile the authoritative scenario, revision, plan history and audit events.

CP-SAT uses one search worker and seed 7. An independent validator recomputes benefits and checks deadlines, resource compatibility, availability, overlaps and completed history. Simulated completion records operator attestation at scheduled times, rather than physical execution.

## Existing AWS architecture

```mermaid
flowchart LR
    B[Browser] --> CF[CloudFront]
    CF --> S3[Private S3: static Next.js frontend]
    B -->|HTTPS and temporary bearer session| API[API Gateway HTTP API]
    API --> L[Lambda: Python 3.12]
    L --> CP[CP-SAT, three baselines, independent validation]
    L --> D[DynamoDB: existing session table]
    L --> CW[CloudWatch logs]
    ECR[ECR container image] -. deployment .-> L
    CFn[CloudFormation] -. existing resources .-> L
```

The deployed static frontend calls API Gateway directly. Local development uses Next.js, FastAPI and SQLite. Shared planning/workflow logic supports both persistence adapters. Cloud demo sessions are isolated temporary capabilities with application-enforced expiry and DynamoDB TTL; they are not production user accounts.

The hackathon release reused the existing table, services and IAM permissions. It changed no provisioned capacity, billing mode, memory, timeout, TTL, encryption or frontend configuration.

## Official AWS review and selected weakness

The actual AWS Agent Toolkit **`aws-well-architected-review`** skill reviewed **261 best practices**, covering framework foundations and all six pillars, and produced **14 consolidated findings**. These are review-coverage counts, not a compliance score or AWS certification. [Curated invocation provenance](docs/hackathon/submission/public-evidence/review-provenance.json) preserves hashes of the authentic records without reproducing confidential findings.

We selected repeated DynamoDB writes of large planning payloads: quota/lease updates touched the full session item, and lifecycle changes duplicated unchanged results. Even a GET charged its request counter against a large item. The improvement had a reproducible baseline and a substantive engineering challenge: reduce modeled write work while preserving concurrency and transactional correctness.

## Before and after persistence

```mermaid
flowchart LR
    subgraph Before[Legacy v1]
        A[STATE: scenario, full current result, events, counters, lease]
        H[PLAN: full historical result copies]
    end
    subgraph After[New v2: same table]
        M[META: counters, owned lease, expiry, matching state version]
        S[STATE: mutable scenario, events, lifecycle and result pointer]
        P[PLAN: compact history and lifecycle metadata]
        R[RESULT: immutable plan, baselines, original scenario, execution]
        S --> R
        P --> R
        S -. atomic version advance .-> M
    end
```

RESULT is published once inside the state/history transaction. Counter and lease updates use META; approval/completion update mutable metadata and hydrate the original API shape. STATE still contains the current scenario and bounded events, so this is a bounded normalization rather than constant-size business state.

Preserved protections include revision compare-and-swap, atomic publication, quota enforcement, owned/unexpired leases, session isolation, expiry checks, independent validation and authoritative state/history reconciliation. Existing v1 sessions retain their layout until normal expiry; compatible binaries read/write both versions. Transactions were retained throughout.

## Before-and-after evidence

### Local persistence experiment — capacity is modeled

Frozen baseline and candidate ran the same 22-request workflow with identical scenarios, saved valid solver results and normalized API responses. Six cohorts × two versions × six replays produced **72 successful workflows / 1,584 successful local handler requests**. Capacity is modeled from item/operation traces in Moto; **no AWS ReturnConsumedCapacity was measured**.

| Sample workflow metric | Baseline | Candidate | Interpretation |
|---|---:|---:|---|
| Modeled write units | 851 | 238 | **72.03% fewer** |
| Modeled read units | 116 | 109 | Sample improves; other scenarios can read more |
| Storage API calls | 64 | 82 | Hydration adds calls |
| Local Moto workflow median | 168.07 ms | 191.67 ms | **14.04% slower** |
| Generated-state GET: modeled write units | 20 | 1 | **95% fewer counter-write units** |
| Generated-state GET: modeled read units | 5 | 5 | Unchanged read units |

The 95% result describes the write incurred by quota accounting during a read endpoint. It does not mean 95% fewer reads or a write-free GET. Small-custom modeled read units rise **54 → 63 (+16.67%)**. All measured local persistence cohorts were slower. These timings exclude real network, Lambda and solver execution; synthetic size fixtures are not production traffic. [All cohorts and raw latency samples](docs/hackathon/submission/public-evidence/local-benchmark.json).

### Local startup correction — separate experiment

Historical original-image evidence already showed initialization timeouts. We investigated instead of attributing later 503s to the persistence change. Deferring CP-SAT and OR-Tools version imports reduced candidate module initialization by **approximately 67.5% locally** in matched Python 3.12 containers.

| Local candidate median | Before lazy import | After |
|---|---:|---:|
| Module initialization | 653.40 ms | 212.41 ms |
| First computation after initialization | 28.93 ms | 483.12 ms |
| Cold initialization through first computation | 682.69 ms | 696.11 ms |

The work moves into the first computation. This is not an overall first-computation speedup or proof of AWS cold-start reliability. Three samples per image, uncontrolled host caches and one CPU/two GiB local limits constrain inference. [Saved startup measurements](docs/hackathon/submission/public-evidence/local-initialization.json).

## Regression and final AWS verification

| Evidence | Result |
|---|---|
| Backend, each corrected Python 3.12 image | **188 passed**, 13 existing skips |
| Frontend, saved `npm test` run | **50 passed**, zero failures |
| Final CloudFormation / Lambda update | **UPDATE_COMPLETE / Active / Successful** |
| Existing AWS resource identities | **All nine preserved** |
| Single final health check | **HTTP 200, 2.43 seconds**, no retry |
| First approved live optimization request | **3.64 seconds API end to end**, reported solver 1.347 seconds, status OPTIMAL |
| Final workflow | Fresh v2 generation, approval and one task completion; independent plan/three-baseline validation; isolation and state/history reconciliation passed |
| Legacy compatibility | Existing v1 session continued before expiry and remained unchanged after the v2 workflow |

The final phase used 15 requests, one session and one computation, with zero observed HTTP errors/throttles. SDK-internal retries were not measured. The v2 layout is supported by exact tested-image/factory configuration; no direct AWS physical marker read was available. Earlier failed health checks remain part of the recovery record.

Release used compatibility first, strictly verified image-only CloudFormation changes and a retained corrected compatibility rollback target. No infrastructure expansion or IAM changes were used to obtain success. [Curated live evidence](docs/hackathon/submission/public-evidence/live-functional-results.json).

## Local reproduction

The following commands are for later local reproduction; they were not rerun during submission preparation. Prerequisites: Python 3.12–3.14, Node.js 20.9+ and npm; released images used Python 3.12.15. This workspace uses `rtk proxy`; outside it, the underlying command can be run directly.

```powershell
rtk proxy python -m venv .venv
rtk proxy .\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock.txt -r backend\requirements-cloud-test.txt
rtk proxy npm.cmd --prefix frontend ci
rtk proxy powershell -NoProfile -File .\Start-DryStock.ps1
```

Open `http://127.0.0.1:3000`; the local backend uses SQLite and requires no AWS access.

```powershell
rtk proxy .\.venv\Scripts\python.exe -m pytest -c backend\pytest.ini -q backend\tests
rtk proxy npm.cmd --prefix frontend test
rtk proxy .\.venv\Scripts\python.exe sam\hackathon_benchmark.py --repeats 5 --output artifacts\reproduced-persistence-benchmark.json
```

The benchmark uses Moto and saved fixtures, never live AWS capacity. Choose a new output path to preserve authentic evidence. [Reproduction scope, source hashes and prerequisites](docs/hackathon/submission/public-evidence/reproduction.md).

## Limitations and submission materials

The fixed provisioned bill was not reduced; actual AWS capacity, billing savings, repeated cold-start reliability, live contention handling and customer financial savings are unmeasured. One bounded live workflow is functional evidence rather than a load test. Remaining mutable state, fully hydrated history and demo-capability authentication limit production applicability.

The public entry should use the [curated evidence package](docs/hackathon/submission/public-evidence/README.md). Historical confidential reports and infrastructure exports remain in the repository/history pending owner-approved curation; this package does not sanitize that history. Authentic originals were preserved privately before documentation changes.

- [Final public write-up](docs/hackathon/submission/write-up.md)
- [Copyable AWS Builder Center content](docs/hackathon/submission/builder-center-submission.md)
- [175-second narration and scene plan](docs/hackathon/submission/video-script.md)
- [Remotion production specification](docs/hackathon/submission/remotion-production-plan.md)
- [Publication/submission checklist](docs/hackathon/submission/checklist.md)

No further cloud testing or live demo recording is authorized under the frozen release. The final cumulative allowance has no fresh sessions or computations left. Submission publication and Git commit/push require owner approval.
