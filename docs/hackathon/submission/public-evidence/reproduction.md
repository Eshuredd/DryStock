# Reproduce locally and interpret correctly

These commands document later reproduction. They were **not executed again during frozen submission preparation**. They authorize no cloud operation. Use the project source plus the preserved local baseline/fixtures, not private AWS credentials or resource exports.

## Prerequisites and tests

Local development supports Python 3.12–3.14; release images used Python 3.12.15. Persistence benchmarks were recorded with Python 3.14.6 / Moto 5.2.3 / boto3 1.43.111. Initialization comparisons used matched Python 3.12 images. Compare versions only within the same experiment/environment.

From the repository root:

```powershell
rtk proxy python -m venv .venv
rtk proxy .\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock.txt -r backend\requirements-cloud-test.txt
rtk proxy npm.cmd --prefix frontend ci
rtk proxy .\.venv\Scripts\python.exe -m pytest -c backend\pytest.ini -q backend\tests
rtk proxy npm.cmd --prefix frontend test
```

Saved release counts are 188 backend passes/13 existing skips per corrected image and 50 frontend passes. Host/runtime differences can change timings; a host run is not the exact baked-image run. `rtk proxy` is the workspace command wrapper and can be omitted elsewhere.

## Matched persistence benchmark

Required existing source files:

- `sam/hackathon_benchmark.py` and `backend/tests/dynamo_capacity_model.py`.
- Frozen original `docs/hackathon/evidence/implementation-baseline/dynamo.py`.
- Saved fictional inputs and valid solver outputs in `docs/hackathon/evidence/implementation-baseline/benchmark-fixtures.json`.
- Current application source, optional Moto dependencies and `backend/tests/test_cloud.py`.

```powershell
rtk proxy .\.venv\Scripts\python.exe sam\hackathon_benchmark.py --repeats 5 --output artifacts\reproduced-persistence-benchmark.json
```

Select a new output file; never overwrite authentic evidence. Moto owns the clients and the replay uses a fixed clock, identical scenarios and saved valid solver results. One metered run plus five uninstrumented timing runs for each of six cohorts and two versions gives 72 successful workflows, 1,584 requests and 144 validated generation outcomes in the recorded run. Random identifiers are normalized for response comparison. Source hashes are preserved alongside the original evidence.

Write units round the larger before/after item to 1 KiB and apply the transaction multiplier; strong reads round to 4 KiB and Query accounts for aggregate bytes. Numeric encoding is approximate. Instrumentation probe reads are excluded. Failed/retried-operation capacity, real partitions/burst credits, network and Lambda are not modeled.

The sample's 851 → 238 modeled WU is a whole-workflow result. Generated-state GET's 20 → 1 modeled WU is its request-counter write; read units remain 5 → 5. Hydration raises calls from 64 to 82, and the recorded sample local workflow median is 14.04% slower. Other scenarios can read more.

## Initialization evidence

`local-initialization.json` preserves three fresh-container samples per image/mode from identical dependency layers, 1 CPU/2 GiB limits, network disabled. Import-only timings and first/warm computation timings are separate. Host caches are uncontrolled. Median module startup improves by about 67.5%, but first compute absorbs deferred imports and cold initialization-plus-compute does not improve materially.

The original harness is retained in the source evidence at `docs/hackathon/evidence/lazy-solver/measure.py`; exact replay needs the already-tested local baseline/corrected images and local validation dependencies. This package does not distribute private registry access or create new container images. Saved numeric evidence remains inspectable without Docker.

## Actual live evidence boundary

`live-functional-results.json` and `live-request-ledger.json` preserve the final AWS checks. The 3.64 seconds is client API end to end; 1.347 seconds is returned solver timing. A reported OPTIMAL result was independently checked for scenario identity, feasibility and totals; validation does not rerun the optimizer. The v2 marker was not read directly; the mode follows exact tested image/factory configuration.

No ReturnConsumedCapacity, repeated cold environments, p95/p99, production load test, live contention/chaos test, SDK retry census, lower bill or real customer savings was measured. The actual deployment reused existing resources and preserved all nine identities. Live frontend recording/replay is frozen: no sessions or computations remain in the combined allowance.
