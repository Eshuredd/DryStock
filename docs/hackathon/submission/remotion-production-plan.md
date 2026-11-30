# Remotion production plan — saved evidence, 175 seconds

**Plan only.** No Remotion project, package installation, generated image, video render, recording or publication was performed. Application development and cloud activity remain frozen. Use a later owner-approved local rendering environment; verify/pin its installed Remotion version when implementation is approved. This plan does not prescribe an unverified library version or CLI.

## Delivery specification

- 1920 × 1080, 30 fps, **5,250 frames = 175 seconds**. All scene intervals below are start-inclusive/end-exclusive.
- Proposed composition name: `DryStockHackathonFinal`. Seven local scene components plus shared caption, scope-badge and source-footer components; these names are a production design, not existing application features.
- Final delivery: MP4/H.264, yuv420p, locally recorded voiceover; AAC only when an audio track is supplied. Include title/outro in the 175-second composition. Caption burn-in plus optional local SRT.
- No browser automation, iframe, API fetch, live terminal command, cloud call or fresh computation. Data is imported from the curated JSON/CSV below and treated as immutable.
- Use vector text, boxes and bars. No new image assets. Existing screenshots are excluded by default because the text audit did not inspect their pixels; use one only after separate frame-level owner review.

## Visual system

Reuse the application's saved palette: cream `#f6f7f2`, ink `#21352b`, green `#276746`, muted `#52644f`, line `#dce4d7`; warm amber for overhead/qualification panels. Use local Segoe UI/Arial fallbacks; no remote fonts or stock assets. Keep original voiceover or silence; add music only with cleared rights and owner approval.

Use a 96-pixel safe margin. Titles 56–68 px, key figures 88–112 px, body 30–36 px, captions at least 32 px, source/qualification footers at least 26 px. Keep one focal metric per beat. White/cream cards and restrained transitions should feel like the existing yard application, not an AWS marketing console.

Scope badges remain on screen for the entire relevant beat:

- **REVIEW COVERAGE** — counts describe the review, not compliance.
- **LOCAL MODELED CAPACITY** — neither production units nor bill savings.
- **LOCAL TIMING / PYTHON 3.12** — import work is deferred.
- **LIVE AWS / ONE WORKFLOW** — actual saved functional observations; no cold-start guarantee.

## Scene schedule

| Scene / proposed component | Frames | Time | Production beats and evidence |
|---|---|---|---|
| 1 `YardProblem` | 0–450 | 0–15 s | 0–4 s title; 4–11 s fictional material/crew/equipment boxes converge on a deadline; 11–15 s workflow labels. Use simple geometric icons/text, labeled fictional illustration. No footage pretending to be a live app. |
| 2 `OfficialReview` | 450–1050 | 15–35 s | Skill name, then 261 reviewed / 14 findings from `review-provenance.json`. Reveal only the selected write-amplification recommendation. Hold the review-coverage qualifier. Never show raw report screenshots. |
| 3 `PersistenceSplit` | 1050–1950 | 35–65 s | Before: large STATE plus full PLAN copies. After: META, STATE, PLAN and a single RESULT with pointers. Animate control updates at META and lifecycle metadata on STATE/PLAN; do not imply STATE is constant-sized. Last 10 s show atomic transaction boundary, revision/owned-lease fences and compatible v1/v2 readers. |
| 4 `ModeledImpact` | 1950–3150 | 65–105 s | 65–78 s bars 851/238; 78–87 s generated-state counter-write inset 20/1 plus read units 5/5; 87–93 s 72 workflows / 1,584 local requests; 93–105 s calls 64/82, Moto median 168.07/191.67 ms, small-custom reads 54/63. Use `benchmark-summary.csv`, `sample-route-accounting.csv`, `claims.json`; retain the local badge and overhead panel. |
| 5 `RecoveryAndTests` | 3150–3900 | 105–130 s | Chronology: earlier initialization failures → approved compatible rollback → local lazy-import investigation → corrected compatibility → candidate gate. No invented log timestamps. Startup 653.40/212.41 ms with local badge, “first computation absorbs import.” Test cards 188/50 with 13 existing backend skips, from `regression-results.json`. |
| 6 `LiveProof` | 3900–4950 | 130–165 s | Replay saved milestone cards from `live-request-ledger.json`: health 200; fresh empty session; generation; approval; task completion; state/history; legacy isolation. Display 3.64 s client API / 1.347 s solver separately. Show nine identities preserved, independently valid plan/three baselines, 15 requests/1 session/1 computation and zero final-phase observed HTTP errors/throttles. Label **Saved AWS evidence replay**. |
| 7 `Close` | 4950–5250 | 165–175 s | Title, project/evidence links and “Deployed • validated • frozen.” Keep “Actual AWS capacity savings unmeasured” visible through the final frame. No extra black/outro frames beyond 5,250. |

The [narration](video-script.md) matches these scene intervals. Shared scene transitions must occur inside the scheduled frames; a 10–12-frame opacity overlap should not extend the total duration. Use deterministic frame-based animation with gentle ease-out and no random simulation. Fade values/boxes, not claims: every metric should finish at its exact saved value.

The current narration contains approximately **349 whitespace-delimited words**. At 140 spoken words/minute it takes about 150 seconds, leaving roughly 25 seconds for pauses and evidence holds inside the 175-second schedule. The average including those pauses is about 120 words/minute; time the actual recording before locking captions.

## Data binding and truthfulness

- Map every displayed figure to [public-evidence/claims.json](public-evidence/claims.json) or a named CSV/JSON field. Do not type a visually rounded percentage without its scope label.
- Bars use a shared zero baseline. For 851/238 use the same linear width scale; percentages are `(before - after) / before`. Generated-state 20/1 belongs in a separate panel with its own 0–20 scale. Never mix those units with live latency.
- The 95% label is **counter-write reduction on a generated-state GET**; read units remain 5. No “95% faster reads” wording.
- Keep hydration overhead on screen for at least the final 12 seconds of scene 4. The latency measurement is historical local Moto persistence work, not AWS end-to-end speed.
- Local initialization improves about 67.5%; show deferred first-compute work in the same beat. Do not present this as 67.5% lower AWS cold-start time.
- Live timings are one observed health request and one optimization request. A timeline animation illustrates saved order and must not invent per-stage server durations. The API-returned solver status is reported OPTIMAL; independent validation checks scenario identity, feasibility and totals without re-solving.
- No display of image registry URIs, account numbers, resource ARNs/IDs, session tokens, real request headers or confidential findings. The curated live ledger already normalizes route identifiers; do not reintroduce originals from raw artifacts.

## Local asset manifest for the producer

| Asset | Use |
|---|---|
| `public-evidence/review-provenance.json` | Actual official skill, coverage and finding count |
| `public-evidence/claims.json` | Consistent final numeric labels |
| `public-evidence/benchmark-summary.csv` | Local model/overhead bars and selected sample row |
| `public-evidence/sample-route-accounting.csv` | Generated-state GET accounting |
| `public-evidence/local-initialization.json` | Local medians and first-computation trade-off |
| `public-evidence/regression-results.json` | Saved 188/50 test counts |
| `public-evidence/live-functional-results.json` | Bounded final AWS outcomes and limitations |
| `public-evidence/live-request-ledger.json` | Actual status/order/client timing, not live capture |
| `video-script.md` | Owner-recorded narration and captions |

Do not copy `artifacts/cloud-update`, full review ledgers, original ZIPs, private preservation archives or unreviewed screenshots into a Remotion public/assets directory. No external video/audio/image service is part of this plan.

## Production and approval gates

1. Owner approves a local Remotion implementation/render and provides recorded narration or approves a local voice workflow. This task prepared the plan only.
2. Build data cards/diagrams in a separate video project without touching application code. Disable network fetches; lock data to the curated manifest. Keep current evidence immutable.
3. Check seven scene boundaries, font/caption readability and both scope badges and trade-offs. Inspect representative frames from every scene, every sensitive-data transition, and the complete encoded video locally. Confirm 5,250 frames and <=180-second final runtime including audio/outro.
4. Compare on-screen values/narration with the claim ledger, validate music/media rights and verify absence of sensitive values. Binary screenshots were not cleared by the text scan.
5. Owner approves public upload. A permitted public video URL and published article URL must be added to the submission; neither can be fabricated or supplied before publication. No upload or submission is authorized by this production plan.
