# Phase C deployed; health gate failed

November 30, 2026 IST. The exact approved candidate change set `drystock-candidate-20261129t192620z` executed successfully. **Functional validation stopped at the first health request, which returned HTTP 503.** No automatic retry or manual rollback occurred. The candidate remains the last verified deployed image; current API health has not been rechecked.

## Deployment evidence

- Before execution, the exact change-set identity, candidate digest, current compatibility template, deployment identity, parameters and all nine resource identities were revalidated. The existing strict image-only verifier passed. The SAM API Body reevaluation had identical processed content.
- At **11:52:42 IST**, CloudFormation was `UPDATE_COMPLETE`, change-set execution `EXECUTE_COMPLETE`, and Lambda `Active` / `Successful` at candidate digest `sha256:841e73ea3325b0dde292590d7cf6b3510c58a6d6436c543c14c83ab66fdeedaf`.
- All **nine registered resource identities were unchanged**, and the live processed template matched the reviewed candidate template. Memory remained 2048 MB, timeout 30 seconds, architecture x86_64 and the existing runtime role/schema configuration remained unchanged.
- Both immutable release images and the three original images were still present. Preserved compatibility rollback digest: `sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1`. No additional images were published.
- The only approved deployment difference was the image URI. No IAM, capacity, billing mode, TTL, encryption, lifecycle policy, frontend or application source changes were made in Phase C.

## Failed safety gate and bounded evidence

After the drain interval, `GET /api/health` at **11:53:31 IST** returned **503**. The request was recorded before sending and was not retried. Phase C used **1 API request, 0 fresh sessions and 0 computations**. Combined Phase B/C usage is **12 / 30 requests, 1 / 2 sessions and 1 / 2 computations**. The remaining numerical allowance does not authorize resuming after this failure.

Read-only CloudWatch evidence for 11:53:16–11:54:59 IST contains:

```text
INIT_REPORT Init Duration: 10000.04 ms  Phase: init  Status: timeout
REPORT Duration: 24959.95 ms  Billed Duration: 24960 ms
Memory Size: 2048 MB  Max Memory Used: 171 MB
```

The returned log window was fully paginated and contained no application messages. This is **time-window association**, not exact correlation of the failed gateway request to a Lambda request. The processed API stage has no access-log configuration, and the failed response's request identifier/body was not retained. A cold-start initialization problem is a plausible explanation; the precise cause of HTTP 503 and the slow initialization remains **unverified**. Successful CloudFormation/Lambda status does not establish healthy API behavior. No logs, metrics or configuration were changed to investigate.

Existing legacy continuation and all fresh v2 generation/approval/completion, independent validation, isolation and state/history checks were **not attempted after the failed gate**. The legacy session's expiry remains **15:39:39 IST**; it was not extended. Phase B's earlier legacy workflow success remains historical evidence only.

## Cost and measurement limits

The existing combined deployment/smoke projection remains **USD 0.217193**, below the **USD 0.50** operational ceiling. It includes the full allowed 30-request envelope and a two-image full-month storage proxy; actual billing has not been refreshed or measured. No new cost-bearing workload was started after the failed health request, and existing recurring infrastructure charges are excluded. This is not an AWS-enforced cap or a claim about the final bill.

**No actual DynamoDB `ReturnConsumedCapacity` measurement was obtained.** The **72.03% sample write-unit reduction remains a local modeled result**. Neither live capacity savings nor successful candidate workflow behavior is claimed.

## Next authorization

Deployment and smoke traffic are stopped. No manual rollback authority was granted. The safe rollback target is the retained compatibility image, through a newly prepared, strictly verified image-only change set with unchanged parameters/resources. The existing rendered compatibility template is preserved privately; an executable rollback change set has not been created. Do not use the original pre-v2 binary, add images or change runtime settings as an automatic recovery step.

Owner approval is required before preparing/executing that rollback or resuming diagnostic invocations. A compatibility rollback would restore the previously validated image; it is **not a demonstrated fix for the initialization problem**. Any renewed smoke must retain the remaining ceilings and stop on failure.

[Sanitized deployment summary](evidence/release-phase-c/verified-summary.json), [cumulative request ledger](evidence/release-phase-c/smoke-ledger.json), [platform log evidence](evidence/release-phase-c/failure-log-summary.json) and [cost projection](evidence/release-phase-c/cost-projection.json) are preserved locally. Raw identifiers, templates, logs and session material remain outside the repository; the summary includes their SHA-256 hashes. Existing official review evidence was preserved. No commit or push was performed.
