# Submission checklist — development frozen

Conservative deadline: **December 1, 2026, 02:30 IST**. This checklist reuses [the saved official requirements](../evidence/hackathon-rules.md), checked November 29; it does not assert that the entry has been submitted.

## Ready locally

- [x] Official AWS Well-Architected Review skill used; original invocation/review evidence preserved privately/in the existing evidence set.
- [x] Selected recommendation implemented: control/result separation, with transactional and compatibility protections.
- [x] Reproducible local modeled benchmark and trade-offs preserved.
- [x] Corrected candidate deployed; one live v2 workflow and legacy continuation passed.
- [x] Sanitized final results, exact image/change-set provenance and request ledger saved.
- [x] [Public write-up draft](write-up-draft.md), [175-second video script](video-script.md) and [curated skill provenance](official-review-provenance.json) prepared.
- [x] Development and cloud testing frozen. No new code, images, releases or speculative corrections.

## Owner completion actions

- [ ] Review the draft and publish a write-up covering project, actual skill recommendation, selection reason, implementation and before/after evidence.
- [ ] Record/edit/publish a **public video no longer than three minutes** on a permitted host. Use saved evidence; no new live workflow is authorized. Verify rights and inspect frames for sensitive information.
- [ ] Confirm the public project/code link and all article/video/evidence links work without sign-in: https://github.com/Eshuredd/DryStock.
- [ ] Resolve the previously documented public-artifact curation decision in [the existing audit](../public-artifact-review.md). Current repository/history contains material labeled confidential and detailed infrastructure exports. This task did not remove it, rewrite history, change visibility or authorize further publication. Publish only curated evidence; retain authentic originals privately.
- [ ] Confirm participant/team eligibility against the Terms: age/profile/residency/employee restrictions, original-project rights, one entry, maximum five team members. Existing AWS project eligibility alone does not confirm personal eligibility.
- [ ] Enter the published write-up, public video and project/code links in the official submission form; submit before the conservative deadline and retain the confirmation. No external submission or publication was performed by this task.

Official event: [Let the Agent Review You](https://builder.aws.com/build/hackathons/7a94862a-95ea-37c2-9644-710d158a1316/let-the-agent-review-you).

## Claim guardrails for the entry

- Say **“72.03% fewer modeled write units in the matched local sample workflow”**, not measured production capacity or bill savings. Show extra calls/read and latency trade-offs.
- Say **“one live AWS workflow passed”**, not proven scalability, live contention handling or cold-start reliability. Final-phase HTTP errors/throttles were zero; earlier 503s and unmeasured SDK internals remain limitations.
- Yard prices/weather/loss estimates are fictional. Do not portray 35,809 or any other objective value as actual customer money saved.
- Final cumulative approved traffic: **29/30 requests, 2/2 sessions, 2/2 computations**. The one remaining request is not permission to resume testing; no session/computation allowance remains. A new live recording needs separate bounded traffic/cost approval if essential.
- Cost projection: **USD 0.274381** within the **USD 0.50** operational ceiling; actual charges unmeasured and existing recurring charges excluded.
- Preserve corrected compatibility as rollback. Manual rollback, commits, pushes, visibility/history changes and external publication require explicit owner action/approval.
