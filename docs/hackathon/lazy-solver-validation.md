# Lazy OR-Tools loading: local validation and release decision

November 30, 2026 IST. **Local validation passed; neither corrected image is published or deployed.** The live application remains on the earlier compatibility image, whose last authorized health check returned 503. This change does not prove a fix for the AWS initialization problem.

## Exact change

Baseline commit: `8ad190579040b846383517e5af508bd97a2d0259`, with a clean working tree before edits. Only two production files changed:

- `backend/app/optimizer.py`: move `from ortools.sat.python import cp_model` from module scope into the start of `optimize()`.
- `backend/app/engine.py`: move `from ortools import __version__ as ortools_version` from module scope into the start of `execute()`. Leaving this import at module scope would still load OR-Tools during health and validation.

Solver parameters, seed 7, single search worker, objective/model construction, result metadata and independent validation are unchanged. There are no native solver types in annotations; fresh-interpreter `get_type_hints()` checks pass with OR-Tools imports blocked. Engine/dynamo/scenario-input imports no longer pull OR-Tools into noncompute paths. Persistence code and cloud handler hashes match the baseline exactly.

Four added regression cases cover blocked-import health/annotations, blocked-import v1/v2 persistence/independent validation, and deterministic first/warm computation. The v1/v2 cases hydrate a saved valid result, reject tampering, approve, complete, reconcile state/history and check session isolation without importing OR-Tools. No optimizer, transaction, CAS, quota, lease, TTL or API-contract behavior was changed.

## Matched initialization and computation measurements

Both corrected local images inherit the exact previously tested Python **3.12.15** image and dependency layers. The build copies only `engine.py` and `optimizer.py`; compatibility adds the existing schema-1 environment setting. Baked-file inventories confirm that only those two application files differ. No package download, base refresh or dependency upgrade occurred. Local image IDs in evidence are **not new registry-returned deployment digests**.

Final experiment: three fresh containers per version/mode, alternating order, Linux/amd64, 1 CPU / 2 GiB limits, network disabled, read-only root filesystem, no human credentials. Each run imports the handler, calls health, performs one real first computation and one warm computation, then independently validates the plan and all three baselines. No persistence-capacity benchmark was repeated.

All values below are local medians in milliseconds:

| Measurement | Candidate before | Candidate lazy | Compatibility before | Compatibility lazy |
|---|---:|---:|---:|---:|
| Handler module initialization | 653.40 | 212.41 | 662.33 | 207.93 |
| First computation after initialization | 28.93 | 483.12 | 28.47 | 463.61 |
| Warm computation | 25.53 | 25.87 | 25.28 | 25.72 |
| Cold initialization through first computation | 682.69 | 696.11 | 692.03 | 671.42 |

The optimization **moves import work**, rather than removing it. Candidate cold initialization plus first computation is slightly slower in these samples; no total first-computation speedup or monetary saving is claimed. Direct health calls after module import took 0.023–0.044 ms. Before images loaded OR-Tools during initialization; corrected images did not. Both loaded CP-SAT during the first computation.

All 24 generation outcomes had identical semantic output after excluding only the measured `solve_seconds`: tasks, resource assignments, ordering, solver status/bound, three baselines, independent validation, scenario hash and runtime metadata match. The sample result remained OPTIMAL with fictional planned value 35,809; it is not a real customer saving.

Fresh Python/container measurements exclude Docker startup, Lambda provisioning/runtime behavior and real DynamoDB networking/retries. Host filesystem caches are uncontrolled and three samples do not establish tail latency or worst-case solver behavior. The earlier incomplete timing attempt had a missing Region in the mocked environment and overlapped regression load; it was excluded and retained privately. Final timings ran after regression completion.

## First computation, timeout and lease checks

A separate fresh-process Moto workflow exercised real generation through the cloud handler, actual quota/owned-lease admission, atomic publication, release and authoritative state/history reconciliation. One workflow per image/mode:

| First handler computation | Before ms | Lazy ms | Lazy lease time remaining at publication |
|---|---:|---:|---:|
| Candidate / v2 | 52.70 | 576.14 | 34.25 seconds |
| Compatibility / v1 | 55.15 | 505.79 | 33.71 seconds |

Owned-lease identity matched at publication, unexpired lease checks passed and the lease was removed afterward. Both corrected runs completed within the unchanged **30-second Lambda timeout / 35-second lease**, using a decreasing local remaining-time context. Including measured application imports remained below 0.71 seconds locally. This handler probe imports Moto/boto3 before timing application import and excludes mock setup, so its import timings are not substituted for the clean startup experiment above.

**AWS first-computation safety remains unverified.** The 5-second CP-SAT search limit does not bound native import, model construction, database latency or retries. Deferring imports consumes the first invocation's execution budget; a slow AWS native import could still exceed 30 seconds. No timeout, memory or lease was enlarged to make the test pass. A separately approved bounded live first computation remains mandatory before claiming release success.

## Regression results

- Corrected candidate: **188 passed, 13 skipped**, 50.54 seconds.
- Corrected compatibility: **188 passed, 13 skipped**, 46.58 seconds.

These are complete backend suites in the baked Python 3.12 images with network disabled and existing local validation dependencies. The existing schema-specific skips remain; the new tests all pass. One existing Starlette/httpx deprecation warning occurred in each run. Existing stale revision, transaction failure, concurrent command, owned lease/expiry, isolation, hydration, independent validation and v1/v2 compatibility coverage ran. Frontend code is unchanged; its suite and the persistence benchmark matrix were not repeated.

## ECR retention and cost gate

A fresh read-only inventory confirms **five images**, including both existing release images. The keep-five/any-tag/expire policy remains **owner-attested**; its direct policy read was previously denied and was not repeated. No lifecycle preview or policy change was executed.

With no other pushes or policy/evaluation changes:

- One corrected-image push creates six images and makes the oldest original eligible for expiration.
- Two corrected-image pushes create seven images and make the two oldest originals eligible. Existing candidate and compatibility rank third and fourth newest and remain inside keep-five.

Immutable tags do not override an any-tag count policy. Eligibility can lead to deletion within 24 hours; keep-five is not a pin protecting deployed/rollback images. [AWS lifecycle evaluation rules](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html). The retained original compatibility digest remains `sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1`; freeze unrelated pushes.

**The current no-delete constraint does not authorize automatic expiry of existing originals.** Before publishing, the owner must either explicitly accept the identified expiry consequence or separately authorize sufficient retention protection. No permission to change policy, delete images or create another repository is inferred. The affected digests are listed in the sanitized retention assessment for concrete review; revalidate inventory/policy at publication time.

The updated planning projection is **USD 0.274381**, below the existing **USD 0.50** ceiling. It includes the full 30-request smoke envelope and four release images for a full month, without deletion/deduplication/credit savings. Additional corrected-pair storage proxy is USD 0.057188 using local reported sizes and the previously sourced USD 0.10/GB-month price. Actual registry billable size and charges are unmeasured; existing recurring infrastructure is excluded. No live smoke, DynamoDB data operation, image publication or deployment ran in this task.

## Smallest safe next release and decision

**One bounded compatibility-first attempt is technically justified by the local evidence, conditional on the retention gate and explicit approvals. It is not yet authorized or ready to execute.** Do not pursue further speculative changes if this attempt fails.

1. Resolve the exact lifecycle-expiry consequence. Approve publishing the tested corrected compatibility image to the existing immutable repository and preparing an image-only change set. Record the registry-returned digest; do not substitute a local image ID. Preserve the existing compatibility image and private rendered templates.
2. Verify the exact processed-template/image-only difference, all nine identities, unchanged roles/configuration and cost projection. Obtain execution approval for that concrete change set. Deploy corrected compatibility and use one health request. Stop on failure without retrying or automatically switching images.
3. Only after compatibility health passes, obtain publication/preparation approval for the corrected candidate, verify its change set, and obtain separate candidate execution approval. Keep corrected compatibility as the preferred schema-compatible rollback target, with explicit rollback authority before using it.
4. Within the existing remaining **17 requests / 1 fresh session / 1 computation**, use one candidate health request and one fresh v2 generation/approval/completion workflow, independently validating the real result and authoritative state/history. Two release health requests plus ten v2 workflow requests leave five for bounded legacy continuation/isolation checks. The original legacy session expires at **15:39:39 IST**; if expired, report the live-continuation limit instead of creating a replacement or extending TTL. These traffic steps need explicit renewed approval after the previous health failures.
5. Stop on errors, throttling, correctness/lease failures, retention drift or cost overruns. Manual rollback needs explicit authorization. No IAM, memory, timeout, billing, capacity, frontend or other infrastructure change is included. Recommend stopping release experiments by **November 30, 22:30 IST** to preserve four hours for the **December 1, 02:30 IST** submission deadline.

No actual AWS cold-start improvement or `ReturnConsumedCapacity` saving is established. The earlier 72.03% sample write reduction remains local modeled evidence. Current live service health is still the failed compatibility check; local success does not supersede it.

## Evidence and reproduction

[Summary](evidence/lazy-solver/verified-summary.json), [raw matched measurements](evidence/lazy-solver/measurements.json), [candidate tests](evidence/lazy-solver/candidate-tests.log), [compatibility tests](evidence/lazy-solver/compat-tests.log), [baked source hashes](evidence/lazy-solver/source-provenance.json), [retention assessment](evidence/lazy-solver/retention-assessment.json), [cost projection](evidence/lazy-solver/cost-projection.json) and [exact production diff](evidence/lazy-solver/source-change.diff) are preserved. Existing official review, persistence benchmarks and all prior release evidence are unchanged.

From the repository root, using the existing baseline images and validation dependency directory:

```powershell
rtk proxy docker build --pull=false --network=none --platform linux/amd64 --provenance=false -f docs/hackathon/evidence/lazy-solver/Lazy.Dockerfile -t drystock-persistence:lazy-candidate .
rtk proxy docker build --pull=false --network=none --platform linux/amd64 --provenance=false -f docs/hackathon/evidence/lazy-solver/Compatibility.Dockerfile -t drystock-persistence:lazy-compat .
rtk proxy python docs/hackathon/evidence/lazy-solver/run-tests.py --validation-deps <EXISTING_LOCAL_VALIDATION_DEPS> --output-dir <PRIVATE_NEW_TEST_OUTPUT>
rtk proxy python docs/hackathon/evidence/lazy-solver/measure.py --validation-deps <EXISTING_LOCAL_VALIDATION_DEPS> --output-dir <PRIVATE_NEW_MEASUREMENT_OUTPUT>
```

Run tests and measurements sequentially. The harnesses never pull images, publish, invoke AWS or collect credentials; Moto operations are local doubles. No commit or push was performed.
