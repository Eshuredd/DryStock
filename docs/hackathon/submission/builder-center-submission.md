# Copyable AWS Builder Center submission content

Local final copy, not an external submission. Portal field names/limits were not rechecked under the no-AWS-call constraint; use these blocks for the matching prompts. The published article and video URLs remain unavailable until owner-approved publication. Do not submit their placeholders.

## Project title

```text
DryStock: smaller DynamoDB writes with transactional safety
```

## Short summary

```text
An official AWS review led us to separate control records from immutable plans: 72.03% fewer modeled sample write units, preserved safety and a live-validated release.
```

## Project description / what we built

```text
DryStock schedules material-protection work in a simulated recycling yard before rain, using limited crews, forklifts, tarps and covered storage. It compares CP-SAT with three greedy strategies and supports approval, task completion and replanning. Weather, prices and loss estimates are fictional.

The official AWS Agent Toolkit aws-well-architected-review skill reviewed 261 best practices and produced 14 consolidated findings. We selected write amplification: quota/lease updates touched large session items and lifecycle transitions rewrote unchanged planning results.

We separated META control records and immutable RESULT payloads from mutable STATE/PLAN metadata in the existing DynamoDB table. Revision compare-and-swap, atomic transactions, owned/unexpired leases, quotas, expiry, session isolation and independent validation remain. Legacy v1 and new v2 sessions remain compatible.

The identical local sample workflow modeled write units falling from 851 to 238: 72.03% fewer. Generated-state GET counter writes fell from 20 to 1 modeled units: 95% fewer, with read units unchanged at 5. The saved matrix contains 72 successful workflows and 1,584 local requests. These are modeled units, not actual AWS consumed capacity or billing savings. Hydration adds calls, local persistence latency is slower and some scenarios read more.

The corrected images each passed 188 backend tests; the saved frontend run passed 50. We investigated a pre-existing initialization issue and deferred solver imports, reducing local module initialization by about 67.5% while shifting work into first computation. This does not establish AWS cold-start reliability.

The final AWS candidate deployed successfully with all nine resource identities preserved. One live optimization request completed in 3.64 seconds API end to end; the returned plan and three baselines independently validated. Approval, one task completion, legacy continuation, isolation and authoritative state/history reconciliation passed. Development and cloud testing are frozen.
```

## Recommendation surfaced by the AWS skill

```text
Separate frequently updated quota and lease/control data from large immutable planning results. Keep result publication and state/history changes atomic, preserve revision/lease fences, and hydrate the existing API shape for compatibility. This addresses the review's repeated full-item control writes and duplicated immutable-result rewrites.
```

## Why we chose it

```text
The recommendation offered a measurable before/after access-pattern improvement in an existing AWS application, with a meaningful correctness challenge. We could compare identical workflows and preserve transactions, quota enforcement, lease ownership, session isolation and independent validation. The bounded same-table design avoided new services, IAM changes and migration risk before the deadline.
```

## Results and limitations

```text
LOCAL: 851 -> 238 modeled write units per identical sample workflow (-72.03%); generated-state GET counter writes 20 -> 1 (-95%); 72 successful workflows and 1,584 successful local handler requests. Calls increase 64 -> 82; sample Moto median increases 168.07 -> 191.67 ms (+14.04%); small-custom modeled reads increase 54 -> 63. Local module initialization falls 653.40 -> 212.41 ms, with deferred first-computation overhead.

LIVE AWS: final deployment UPDATE_COMPLETE; Lambda Active/Successful; nine identities preserved; one health check 200; first approved optimization 3.64 seconds API end to end; independently validated plan/three baselines, lifecycle, legacy continuation and v2 isolation/state/history checks passed.

Actual ReturnConsumedCapacity, lower AWS bills, repeated cold-start reliability and real customer financial savings were not measured. Internal SDK retries were not independently collected. The final live workflow is bounded functional evidence, not a load test.
```

## Required links

Project/code — ready to copy after owner public-artifact review:

```text
https://github.com/Eshuredd/DryStock
```

Published write-up — publish the final [article](write-up.md), then replace:

```text
{{PUBLISHED_WRITEUP_URL_REQUIRED}}
```

Public video — render/review/publish the <=180-second video, then replace:

```text
{{PUBLIC_VIDEO_URL_REQUIRED}}
```

Optional evidence link after the curated package is published:

```text
{{PUBLIC_EVIDENCE_URL_OPTIONAL}}
```

## Final owner gate

Confirm participant/team eligibility and public-artifact curation, verify every required link without sign-in, then submit before **December 1, 2026, 02:30 IST** and retain confirmation. No publication, repository/history/visibility change or submission has been performed. See [checklist](checklist.md).

## Judging alignment — editorial check, not extra portal fields

| Official criterion | Evidence in this entry |
|---|---|
| Technical Innovation & Originality | Applying the control/result split while preserving atomicity, revision and lease fencing, compatibility and independent validation |
| Craft & Execution | 188 backend/50 frontend passes, image-only staged release, compatible rollback and bounded successful AWS workflow |
| Usefulness & Impact | Matched modeled write reduction, precisely scoped read-route benefit and disclosed call/read/latency costs |
| Creativity & Storytelling | Seven-scene problem → review → change → measured trade-offs → recovery → live proof narrative |

The saved rules give these criteria equal weight. Engineering complexity is execution risk, not a separate judging bonus; no score or likelihood of winning is asserted.
