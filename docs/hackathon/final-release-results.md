# Final candidate release and functional validation

November 30, 2026 IST. **The approved candidate deployed and its bounded live workflow passed. Development and cloud testing are frozen for submission.**

## Verified deployment

Exact change set `drystock-lazy-candidate-20261130t074935z` was revalidated against its saved identity, registry digest, processed templates, nine resource identities and rollback retention before execution. The existing strict image-only verifier passed again.

- CloudFormation: **UPDATE_COMPLETE / EXECUTE_COMPLETE**.
- Lambda: **Active / Successful** at candidate digest `sha256:c0d06c718dc886030d69778e6341ac1865903e24ae93e0e938d53a015b9a667c`.
- All **nine registered resource identities**, parameters, roles and runtime settings unchanged. The live processed template equals the reviewed candidate template; only the image URI changed. No IAM, memory, timeout, table capacity/TTL/billing, encryption, lifecycle or frontend change occurred.
- Corrected compatibility digest `sha256:e51a6a7eec3ba19dac4643257bbe85d4b122d4fe5c51fb31c3756455a17c7204` remains the preferred rollback target. Both older release images were also retained in the last seven-image inventory. No additional images were published in this phase and no manual rollback occurred.

## Actual live functional observations

The single authorized candidate health request returned **HTTP 200 in 2,432.21 ms**, without retry. The fresh session then completed one generation, approval and completion of one scheduled task, followed by authoritative state/history checks.

| Check | Result |
|---|---|
| First approved computation after release | **3,639.39 ms API end to end**; returned solver time **1.347 s**, status **OPTIMAL** |
| Independent result validation | Returned plan and all three baselines validated locally against the initial authoritative scenario; no local optimizer rerun |
| Lifecycle | Approval kept revision 0; one task completion advanced to revision 1; returned immutable planning payloads stayed equal |
| Independent completion validation | Passed against the updated scenario and completed task history |
| Authority | GET state and GET history matched generation/completion responses exactly |
| Isolation | Fresh session began with no plan/history; legacy state/history remained unchanged after the v2 workflow |
| Legacy continuation | Passed at **13:45:37 IST**, before its **15:39:39 IST** expiry, and passed the post-workflow isolation checks; TTL was not extended |
| Observed errors/throttling in this phase | **0 HTTP errors, 0 HTTP throttles**; no requests retried |

The v2 creation mode is established from the exact tested/deployed candidate image and factory default with unchanged Lambda environment. No separately authorized direct DynamoDB identity was available, and no physical schema marker was read. Functional behavior is observed live; physical layout is supported by source/image provenance and local factory tests.

Client API timing includes transport and server work. Returned solver time covers the solver's reported scope, not the whole invocation. Neither measurement proves Lambda cold/warm classification or repeated cold-start reliability. SDK-internal retries/throttles were not independently collected. No live concurrency/chaos test or browser UI regression was added.

## Budget and traffic accounting

Final phase: **15 API requests, one fresh session, one computation**, within 16/1/1. Combined approved smoke: **29/30 requests, 2/2 sessions, 2/2 computations**. One request remains numerically, but testing is frozen; there is no fresh-session or compute allowance left. Do not open a live frontend or replay a workflow for a video under this allowance: automatic fetches and generation could exceed it. Use the saved evidence or obtain separate bounded traffic approval if a new live recording is essential.

The **USD 0.274381** planning projection remains below the **USD 0.50** incremental operational ceiling; actual billed charges were not measured. Earlier candidate/rollback 503s remain preserved historical observations and are not erased by this successful phase. The final phase itself had no observed errors.

## Claims and limitations

**Live AWS evidence:** exact image-only deployment, healthy response, one validated generation/lifecycle workflow, legacy continuation and API isolation/reconciliation.

**Local modeled evidence:** sample write units **851 → 238**, a **72.03% modeled reduction** in the matched local persistence workflow. This is **not actual AWS ReturnConsumedCapacity**, measured production savings, reduced provisioned billing, carbon savings or proven cold-start reliability. Read/hydration and local latency trade-offs remain in [benchmark results](benchmark-results.md).

Development is frozen. No further corrective release, speculative fix or automatic manual rollback is authorized. Manual rollback requires explicit owner authorization and must use corrected compatibility. Local [submission materials](submission/checklist.md) reuse existing evidence; public write-up/video publication, final submission and any Git commit/push remain owner actions or require explicit approval.

[Sanitized deployment summary](evidence/final-candidate-release/verified-summary.json), [functional results](evidence/final-candidate-release/functional-validation.json), [final phase's 15 requests](evidence/final-candidate-release/final-phase-requests.json) and [raw cumulative request ledger](evidence/final-candidate-release/smoke-ledger.json) are saved. The cumulative ledger retains earlier failure/stop flags; the separate final-phase ledger shows this successful phase. Raw session tokens, states, identifiers, headers and templates remain outside the repository with hashes recorded. Existing official review, regression and benchmark evidence is unchanged. No application code, Git commit or Git push was made during this phase.
