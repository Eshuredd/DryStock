> Superseded draft, retained for provenance. Use the finalized [public write-up](write-up.md) and [copyable submission content](builder-center-submission.md).

# DryStock: smaller persistence writes, with the same safety guarantees

DryStock schedules protection work in a simulated recycling yard before a weather deadline. It uses CP-SAT optimization to assign crews, forklifts, tarps and storage, then supports approval and operator-attested task completion. The application runs on existing AWS Lambda, API Gateway and DynamoDB infrastructure. All yard prices, weather and loss estimates are fictional.

For AWS “Let the Agent Review You,” we used the official AWS Agent Toolkit `aws-well-architected-review` skill to review the workload across all six pillars. We preserved its invocation evidence and reviewed its findings against the source. Two related findings stood out: frequent counter/lease updates touched large session records, and lifecycle transitions repeatedly persisted planning payloads that had not changed.

We chose a bounded persistence change because it had a clear measurement path and a meaningful correctness challenge. Lower write work would not be a useful improvement if concurrent commands could publish partial history, bypass quotas or lose a valid plan.

## What changed

New sessions separate frequently updated control data into a small META record. Validated plans, their three baseline comparisons, the original scenario and execution metadata are stored as an immutable RESULT. Mutable STATE and PLAN records keep revisions, lifecycle status and pointers to that result. The API hydrates the original response shape so existing consumers retain their contracts.

Publication still uses an atomic DynamoDB transaction. State compare-and-swap, matching control versions, owned/unexpired leases, quotas, session isolation and expiry enforcement remain intact. A failed publication cannot leave a result or history entry without its matching state. Independent output validation remains part of the computation/persistence path.

Existing v1 sessions continue in their original layout until normal expiry; new sessions use v2. We deployed a reader compatible with both formats before enabling v2 creation, and retained a compatible rollback image. No new AWS service, table, IAM grant, provisioned capacity or billing-mode change was needed.

## What we measured locally

The frozen baseline and candidate replay the same scenarios, saved valid solver results and 22-request persistence workflow. Capacity is calculated from local item/operation traces using DynamoDB unit rules. **These are modeled units, not actual AWS ReturnConsumedCapacity.**

| Sample workflow | Baseline | Candidate |
|---|---:|---:|
| Modeled write units | 851 | 238 |
| Modeled read units | 116 | 109 |
| Storage API calls | 64 | 82 |
| Historical local Moto median workflow time | 168.07 ms | 191.67 ms |

The sample has **72.03% fewer modeled write units**. The trade-off is explicit: hydration adds calls, local persistence timing is slower, and the small-custom scenario's modeled reads rise from 54 to 63. The benchmark covers six cohorts and 72 successful local workflows, with identical normalized responses and independently validated outputs. Synthetic large-payload cohorts are size-sensitivity tests, not observed production traffic.

The fixed provisioned table bill does not automatically decrease. We claim less modeled write work, with measured local overhead, rather than measured monetary or production-capacity savings.

## The release exposed a separate startup problem

Earlier candidate and compatibility health checks returned 503. Historical original-image logs showed initialization timeouts before the persistence change, so we did not attribute the failure to persistence without evidence. A narrow local correction deferred CP-SAT and OR-Tools version imports until computation. The matched Python 3.12 test reduced local candidate module startup from 653 to 212 ms while moving work into the first computation; total startup-plus-computation remained around 0.7 seconds locally.

The corrected images each passed **188 backend tests with 13 existing skips**, including fresh-process noncompute tests with solver imports blocked and v1/v2 persistence/concurrency protections. Local timings did not prove an AWS fix, so release gates remained mandatory.

## What was actually verified on AWS

The final candidate reached CloudFormation UPDATE_COMPLETE and Lambda Active/Successful with all nine resource identities and runtime settings unchanged. One health request returned 200 in 2.43 seconds. One fresh v2 session generated an OPTIMAL plan in **3.64 seconds API end to end**; reported solver time was **1.347 seconds**. We independently validated the returned plan and all three baselines, approved it, completed one task, and reconciled authoritative state/history. The existing legacy session continued before expiry and remained unchanged afterward.

That final phase used **15 requests, one session and one computation**, with no observed HTTP errors or throttles. No failed request was retried. SDK-internal retries were not measured. This is live functional evidence, not a production load test, an actual AWS capacity comparison or proof of repeated cold-start reliability.

The result is a deployed architectural improvement with preserved safety guarantees, transparent trade-offs and reproducible evidence. We froze development after the final bounded validation and retained corrected compatibility for any explicitly authorized rollback.

Project/code: https://github.com/Eshuredd/DryStock

Curated evidence: [local benchmark results](../benchmark-results.md), [sanitized final AWS results](../final-release-results.md), [official-skill provenance summary](official-review-provenance.json). Replace relative links with their curated public URLs when publishing. Do not publish raw security reviews, session material or infrastructure exports with this draft.
