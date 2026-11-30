# Corrected compatibility release: single health check passed

November 30, 2026 IST. The exact approved change set **`drystock-lazy-compat-20261130t071143z`** executed successfully after fresh identity, digest, strict image-only template, nine-resource and rollback-retention revalidation.

- CloudFormation: **UPDATE_COMPLETE / EXECUTE_COMPLETE**.
- Lambda: **Active / Successful**, resolved image digest `sha256:e51a6a7eec3ba19dac4643257bbe85d4b122d4fe5c51fb31c3756455a17c7204`.
- All **nine physical resource identities**, stack parameters, execution/runtime roles and runtime settings remained unchanged. The live processed template matches the reviewed image-only change. No IAM, memory, timeout, table, billing, lifecycle or frontend change occurred.
- After the drain interval, exactly **one GET /api/health** at **12:55:48 IST** returned **HTTP 200**, body status `ok`, in **1,477.87 ms**. No retry, session creation, computation or manual rollback occurred.
- Last deployment inventory contained six images. Both earlier release images and corrected compatibility remain retained; no additional image was published in this execution phase.

Combined smoke usage is **14/30 requests, 1/2 sessions and 1/2 computations**. Remaining allowance: **16 requests, one fresh session, one computation**. The existing **USD 0.274381** planning projection remains within **USD 0.50**; actual charges are unmeasured.

This establishes **one successful live health response after deployment**. Cold/warm classification and AWS per-module initialization were not measured. No repeated cold-start reliability, causal AWS initialization improvement, live first-computation safety or new v1/v2 workflow success is claimed. Earlier failures remain preserved evidence. Actual DynamoDB consumed capacity is unmeasured; the 72.03% sample write-unit result remains a local model.

## Corrected candidate readiness and approval gate

The tested corrected candidate remains local at image ID `sha256:c0d06c718dc886030d69778e6341ac1865903e24ae93e0e938d53a015b9a667c`. Its identity and validated source hashes were rechecked, without rebuilding or repeating the passed Python 3.12 backend suites (188 passed, 13 existing skips per corrected image).

**Ready to request separate publication/preparation approval; not authorized or executed.** Publish only that tested candidate under a new immutable tag, record the registry-returned digest, prepare an image-only change set and return it for execution approval. Revalidate inventory, roles/parameters, nine identities, budget and retention immediately before each release gate. No candidate change set was created in this phase.

The owner accepted eligibility for automatic expiry of the two identified oldest originals, neither needed by the active deployment or rollback. A single later candidate publication would place corrected compatibility second newest and old compatibility fourth newest under the owner-attested keep-five policy, assuming no unrelated pushes/evaluation changes. Corrected compatibility is the preferred next rollback target because it retains v1 creation and v1/v2 readers with the lazy-import correction; old compatibility is also retained. Manual rollback still requires explicit authorization. No lifecycle preview/policy edit or direct effective-IAM audit was performed.

After separately approved candidate execution, one candidate health check and one bounded fresh v2 workflow must verify first computation, independent result validity, approval/completion, isolation and authoritative state/history within the remaining ceilings. Legacy continuation uses the retained original session only before **15:39:39 IST**; do not extend expiry or replace it automatically. Stop on any unexpected failure; no further speculative correction is authorized. Deadline: **December 1, 2026, 02:30 IST**.

[Sanitized deployment summary](evidence/lazy-compat-execution/verified-summary.json), [single health result](evidence/lazy-compat-execution/health.json) and [cumulative smoke ledger](evidence/lazy-compat-execution/smoke-ledger.json) are saved. Raw templates, responses, identifiers and request material remain private with recorded hashes. Official review, local benchmarks, tests and prior release evidence are preserved. No application code change, Git commit or Git push occurred in this execution phase.
