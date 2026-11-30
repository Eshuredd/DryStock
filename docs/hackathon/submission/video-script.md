# Final narration — 175 seconds

Use saved evidence only. No live frontend capture, new API call, computation, image build or external media service is authorized. The [Remotion plan](remotion-production-plan.md) specifies seven scenes and 5,250 frames at 30 fps. Rendering/recording/publication are separate owner steps.

## 0–15 seconds — the problem

“DryStock plans which material lots to protect before rain, using limited crews, forklifts, tarps and covered storage. The yard data is fictional. The scheduling, approval and replanning application runs on AWS.”

Visual: text/vector yard schematic labeled **Fictional scenario illustration**; short workflow labels Generate → Validate → Approve → Complete. No new UI screenshot or live application request.

## 15–35 seconds — the actual review

“We used AWS Agent Toolkit's official Well-Architected Review skill: 261 best practices reviewed, 14 consolidated findings. We selected write amplification: counters, leases and lifecycle transitions repeatedly touched large planning payloads. The challenge was reducing that work while preserving correctness.”

Visual: curated provenance counts, skill name and the selected recommendation. Coverage is not a compliance score; do not show the full confidential review.

## 35–65 seconds — the architectural change

“The same DynamoDB table now separates small META control records from immutable RESULT payloads. STATE and PLAN keep mutable workflow metadata and hydrate the existing API shape. Transactions, revision compare-and-swap, owned leases, quotas, expiry, isolation and independent validation remain. Compatible binaries support legacy v1 and new v2 sessions. We kept the safety guarantees rather than removing transactions to improve a number.”

Visual: before/after record diagram, followed by three restrained safeguard callouts: Atomic publication; Revision + owned lease; Compatible readers. No resource identifiers or policies.

## 65–105 seconds — measured benefit and trade-offs

“Identical local sample workflows modeled 851 write units before and 238 after: 72.03% fewer. Generated-state GET quota writes fell from 20 to one, or 95%, while read units stayed at five. Across the matrix, 72 workflows and 1,584 local requests succeeded. These are modeled units, not measured AWS capacity. Hydration adds calls from 64 to 82, the sample local median is 14% slower, and some scenarios read more. We show the trade-offs alongside the benefit.”

Visual: **LOCAL MODELED CAPACITY** badge remains visible; correctly scaled bars; route counter-write inset; then an equally visible overhead panel. Do not label either reduction “AWS savings.”

## 105–130 seconds — recovery and regression

“Earlier deployment evidence showed initialization problems before our persistence change. We stopped, used an approved compatible rollback and investigated. Lazy solver imports reduced local module startup by about 67.5%, moving work into first computation. Corrected images passed 188 backend tests; the saved frontend run passed 50. Repeated AWS cold-start reliability remains unproven.”

Visual: saved recovery chronology without recreating a live console; **LOCAL TIMING** badge on 653.40 → 212.41 ms, plus “first-compute cost deferred.” Test cards show 188 backend / 50 frontend; footnote 13 existing backend skips per image.

## 130–165 seconds — actual AWS verification

“We deployed compatibility first, verified image-only changes and preserved all nine resource identities. The final candidate's health check passed. One live optimization request completed in 3.64 seconds end to end and returned an independently validated plan and three baselines. Approval, task completion, legacy continuation, session isolation and authoritative state/history checks all passed. The final phase used 15 requests, one session and one computation, with no observed HTTP errors or throttles.”

Visual: **LIVE AWS — SINGLE BOUNDED WORKFLOW** badge. Replay saved response milestones, never a fake live browser. Show 3.64 s as client API timing, solver-reported 1.347 s separately; nine identities preserved. Keep unmeasured SDK internals in a small readable footnote.

## 165–175 seconds — the entry

“DryStock is deployed, validated and frozen. Code, evidence and trade-offs are linked in the entry. Actual AWS capacity savings remain unmeasured.”

Visual: project title, approved project/evidence links and final claim qualifier. No new demo interaction. Include the outro within 175 seconds.

## Recording checks

Read at roughly 135–145 words/minute, with pauses adjusted to the actual voice recording. Never speed up to hide the qualifications. Verify the final encoded duration is <=180 seconds. Use original narration and owned/licensed media only. No account IDs, ARNs, endpoints, tokens, raw headers, confidential findings or operator paths should appear in a frame.
