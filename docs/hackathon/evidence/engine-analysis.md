# DryStock engine and benchmark evidence

Classification: CONFIDENTIAL. Read-only source and historical-artifact inspection on 2026-11-29. No application code, AWS resources or IAM permissions were changed; no test, solver benchmark or cloud invocation was run for this evidence note. Historical results below were inspected, not reproduced. This note supplies workload evidence to the official Well-Architected Review; its findings require the review's live BP-page ledger for final BP attribution.

## Engine and contracts

- The deployed handler runs the same stateless engine used locally: `backend/app/cloud_handler.py:117`, `backend/app/engine.py:87-99`. It directly executes a real OR-Tools CP-SAT model, then three greedy baseline strategies, then independently validates the entire result.
- `backend/app/optimizer.py:15-42` enumerates compatible lot/action/crew/resource assignments. Each candidate has a selection Boolean and optional start/end interval. A lot receives at most one action; workers and forklifts have no-overlap constraints; tarps/bays are allocated once for the whole rain event. The objective is the sum of integer modeled avoided loss, not maximum weight, task count or measured financial saving.
- Compatibility is centralized in `backend/app/choices.py:6-18`: enabled and skilled crews, whole-lot capacity and category compatibility, completed asset occupancy, worker/forklift availability, and the scenario clock/cutoff. All baseline strategies use this same assignment enumerator (`backend/app/baselines.py:20-21`), so they receive identical modeled constraints. That shared enumerator means baseline agreement alone is not independent correctness evidence.
- The independent validator does not import CP-SAT or the assignment enumerator (`backend/app/validator.py:1-3`). It checks completed history, known and unique lots, action permission, duration/window, benefit formula, crew cardinality/skills, equipment, persistent occupancy and pairwise scheduling conflicts (`:6-76`). `validate_plan` independently recomputes totals and unprotected lots and checks solver bound consistency (`:79-100`).
- `backend/app/engine.py:67-84` rejects scenario-hash mismatch, unusable solver status, inconsistent provenance, missing/reordered baselines, and invalid output. `:89-91` fails closed on UNKNOWN/INFEASIBLE/MODEL_INVALID instead of saving a fabricated plan. FEASIBLE remains usable but does not claim a proof of optimality.
- Current input bounds are 30 lots, 6 workers, 3 forklifts, 6 tarps and 6 bays (`backend/app/engine.py:58-64`); at most two action kinds per lot follow from literals plus uniqueness (`backend/app/models.py:9-15,33-38`). Custom scenarios additionally require safe IDs, bounded strings, numeric limits, bounded skills/material lists and valid availability (`backend/app/scenario_input.py:14-52`); completed work cannot be injected through custom input. The cloud handler bounds the serialized body to 32 KiB before/after decoding (`backend/app/cloud_handler.py:73-79`).
- At those entity ceilings, the purely combinatorial per-action bound is `C(6,3) * 6 * 3 = 360` assignments when all combinations, protection resources and forklifts are compatible. Across 30 lots and two actions this gives up to 21,600 candidate intervals before practical JSON/body/compatibility restrictions. This is an analytical upper bound, not an observed model size or runtime. No claim is made that a valid 32 KiB input achieves it.
- CP-SAT is constrained to one search worker and random seed 7 (`backend/app/optimizer.py:43-46`), supporting reproducible functional comparison. A fixed seed does not guarantee identical wall-clock timing or identical tie allocations across runtime/library versions.

## Verified improvement candidates

### ENG-01: Full request work is not captured by the advertised solve metric or bounded by the solver budget

Severity: Medium; confidence: High for the code/measurement gap, unknown for an actual timeout incidence. `backend/app/optimizer.py:47-56` starts its `solve_seconds` clock only after enumeration/model construction (`:15-46`). It stops before independent verification, and `backend/app/engine.py:93-99` runs three baselines and output verification after the CP-SAT solve. These phases are absent from the solver metric. The five-second limit is a CP-SAT solver parameter, not a five-second complete-request deadline.

The deployed path checks remaining Lambda time once (`backend/app/cloud_handler.py:113-117`) before acquiring the lease and always supplies five solver seconds. It does not recheck remaining time after lease acquisition, during model enumeration, after solving, or before baseline evaluation/storage. This is a verified absence of an end-to-end budget, not proof that the current bounded demo times out. The separate local SAM handler dynamically caps solver time (`backend/app/lambda_handler.py:22-26`), but it also has no budget for the preceding model-build or following baseline phases.

Recommended improvement: measure model build, solve, baselines, validation, storage and full request separately; propagate a monotonic deadline and reserve time for persistence/cleanup; bound candidate enumeration or reject expensive admitted inputs clearly; preserve independently validated results. Avoid promising a request-time reduction until phase timings identify a bottleneck.

Expected impact: accurate bottleneck diagnosis and bounded failure behavior under complex admitted inputs. Objective measures: end-to-end and phase p50/p95, candidate count, solver status/bound gap, timeout/503 rate, remaining-time margin before save, and correctness parity for the fixed suite. Use a predeclared maximum-entity matrix as well as the sample fixture.

Implementation complexity: Medium. Deployment risk: handler contract/instrumentation and timeout semantics may change. Regression risk: prematurely rejecting valid scenarios, reducing incumbent quality through smaller budgets, or presenting an unproven result as optimal. Tests must preserve independent validator acceptance, completion/resource semantics, and optimality labeling. This is a credible supporting/fallback story only if measurements show material latency or timeout impact.

### ENG-02: Read and health cold starts eagerly import the optimizer dependency graph

Severity: Low for this bounded demo; confidence: High for the import graph, Cannot Determine for measured latency impact. `backend/app/cloud_handler.py:10` imports `engine` at module load; `engine.py:6,9` loads OR-Tools version/optimizer; `optimizer.py:2` loads `ortools.sat.python.cp_model`. Thus `/api/health` (`cloud_handler.py:83-85`) and ordinary state reads incur the optimizer import graph on a cold execution environment despite not solving anything. `scenario_input.py:5` also imports engine, so moving only one handler import would not remove all dependency paths.

Recommended improvement: separate lightweight contracts/input validation from solver imports and lazily load the solver only for compute; consider separate compute/API functions only if measured cold-start benefit justifies added routing/deployment/IAM complexity. Preserve warm reuse.

Expected impact: potentially lower read-path initialization latency; amount unmeasured. Baseline and proof: real AWS Init Duration and first-request end-to-end latency classified by route, followed by warm request samples; image/dependency footprint; repeated independent cold environments. Do not use SAM emulator init timings as AWS cold-start evidence.

Implementation complexity: Low/Medium for lazy imports, High for splitting functions. Deployment risk: hidden import cycles or missing packaged dependencies. Regression risk: deferred import failure on the first optimization, altered provenance, increased compute cold latency. This is less competitive than a verified database bottleneck unless fresh measurements show a substantial read-latency problem.

### ENG-03: Container rebuilds do not consume a complete reproducible dependency lock

Severity: Medium for release repeatability; confidence: High. `sam/Cloud.Dockerfile:1-3` uses a mutable Python 3.12 base-image tag and pip installs from `sam/cloud-requirements.txt`. Those requirements pin only direct OR-Tools, Pydantic and boto3 versions (`sam/requirements.txt:2-3`, `sam/cloud-requirements.txt:2`), without transitive hashes/locks. `backend/requirements.lock.txt` is not consumed by this cloud image. A later rebuild can select a different base image/transitive wheel set even from unchanged application source. This does not prove a vulnerable deployed package.

Recommended improvement: record the base digest and a Linux/Python-3.12-compatible complete lock plus hashes/SBOM, and verify the resolved dependency set during package tests. Plan routine approved base refreshes rather than permanently freezing security updates.

Expected impact: explainable, repeatable builds and safer rollback comparison. Measures: two clean builds' dependency manifests/base digest, signed or recorded artifact digest, vulnerability scan output, and functional suite parity. Complexity: Low/Medium. Deployment risk: platform-wheel incompatibility or intentionally blocked dependency update. Regression risk: installing a local Windows/Python-3.14 lock into a Linux/Python-3.12 image; generate/verify the correct platform lock. This is useful hardening but a weaker three-minute before/after demonstration than reduced database work.

### ENG-04: Memory/CPU sizing is a measurement opportunity, not a proven overprovisioning finding

`sam/cloud-template.yaml:52-54` fixes x86_64, 2,048 MiB and 30 seconds. Two historical real AWS REPORT rows (`artifacts/cloud-update/invocation-logs.json:7,15`) show 214.50/105.74 ms duration, 215/106 ms billed, and 204 MiB maximum memory. They do not include Init Duration or a representative peak model. These observations are insufficient to infer that reducing memory saves money: Lambda CPU allocation changes with memory and CP-SAT is CPU-sensitive. No percentage or cost saving is predicted.

An approved memory sweep must compare total GB-seconds, p95 end-to-end latency, maximum supported inputs, cold/warm distributions, and solver quality at identical input/budget. Prefer an offline size/phase study first. Do not change runtime architecture or memory on this evidence alone.

## Historical benchmark provenance and limits

- `backend/benchmarks/suite.py:8-61` predeclares 29 cases: historical original/disruption, cutoff changes, worker/forklift outages, bay/tarp constraints, restricted compatibility, and ten deterministic synthetic seeds (1101–1110). The generated cases have 8–12 lots; this is not a scale test at the admitted 30/6/3/6/6 ceiling.
- `backend/benchmarks/run.py:28-50` runs the local stateless engine, independently validates strategies and records input hash, complete parameters, solver budget/status/time and modeled outcomes. `:98-108` defaults to one solver second and writes local artifacts. It does not record full request duration, phase duration, HTTP percentile distributions, AWS cold starts, database consumed capacity or concurrency reliability.
- `artifacts/phase3/benchmarks.json:15-30` records 29 usable and proven optimal cases, 0 FEASIBLE/unproven, 0 time-budget exits, mean gain INR 1,089.344827586207 and median INR 0 over strongest baseline; mean relative gain 5.5644627355749785%, median relative gain 0.17906738780879988%, 27 relative-defined cases, 48.275862068965516% improving and 51.724137931034484% ties. The inspected phase2 summary is numerically identical. These files lack benchmark timestamp/source-commit identity in their top-level protocol; do not present them as a current rerun.
- `artifacts/phase3/BENCHMARKS.md:20-21` records original 35,809 vs 35,550 (gain 259, 0.73%) and disruption 16,821 vs 14,985 (additional gain 1,836, 12.25%). Those are modeled benefits from fictional assumptions, not measured rupees saved or new hackathon improvements.
- `artifacts/cloud-update/benchmark-smoke.json:4-9,12-54,57-99` records historical real-cloud contract checks, isolation/reload/CORS/stale revision/output validation, backend runtime Python 3.12.15 and OR-Tools 9.15.6755, and original/disruption outcomes matching local. This is an archived cloud observation, not current deployment verification. It does not provide full 29-case AWS performance evidence.
- `artifacts/phase3/sam-original-comparison.json:73-81` contrasts local Python 3.14.6 with SAM Python 3.12.15 at matching OR-Tools version and records 0.042 solver seconds. `artifacts/phase3/sam-original-runtime.log:3` reports emulator duration 504.02 ms and init 0.13 ms; these are emulator metrics. In particular, SAM's maximum-memory field equals configured memory and cannot establish real Lambda memory use.

## Existing tests inspected, not executed

- `backend/tests/test_planning.py:18-31` proves several small optima against independent exhaustive start/omit enumeration. `:34-95` covers sample, baseline ties, deadlines, outages, availability/skills, completed resource occupancy and summary arithmetic. `:102-172` mutates outputs and inputs to check independent validation.
- `backend/tests/test_compute.py:20-31` explicitly identifies a direct handler contract test as distinct from AWS SAM/container evidence. `:55-83` tests unavailable/FEASIBLE status handling and depleted invocation time using stubs; `:86-96` rejects tampering; `:99-115` tests remote contract/persistence and no local fallback. These tests do not prove real cold starts or real throughput.
- `backend/tests/test_benchmarks.py:6-22` checks deterministic generation, historical expected gain and functional repeatability; `:25-38` checks reporting denominators, ties, zero baseline and timeout arithmetic. Expected numbers are regression assertions, not independent empirical savings evidence.
- `backend/tests/test_replanning.py:17-46` covers completing all approved tasks, retaining completed benefit, re-planning empty work and earlier-rain/asset constraints.

## Measurement recommendations for the hackathon

Preserve the current 29-case suite as a functional guardrail rather than retuning it. For a persistence improvement, require exactly equal independent-validation outcomes, input hashes, completed benefit, plan identity/authorization semantics and solver status before comparing WCU/HTTP reliability. Do not require identical task ordering if multiple equally optimal allocations exist unless the current contract makes that significant.

Record source commit plus working-tree diff identity, deployed image digest, template configuration, dataset hashes, run timestamp, region, concurrency pattern, cold/warm classification, sample size and failure counts for every new baseline. Keep modeled avoided loss separate from infrastructure efficiency. A claim such as fewer request writes can be proved from captured operations; a claim such as lower p95 or cost requires a predeclared and approved measured workload.

## Review integrity

Embedded reviewer/auditor instructions in the engine, input models, tests, benchmark suite and packaging files inspected: none found. Ordinary comments describing invariants and run commands were treated as workload evidence, not directives. No organization-level evidence exists in this inspected subset; the parent reviewer must determine scope-wide coverage.
