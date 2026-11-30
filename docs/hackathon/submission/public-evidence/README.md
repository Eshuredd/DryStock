# DryStock curated public evidence

This package contains allowlisted summaries and numeric extracts from preserved evidence. It excludes raw account identifiers, resource ARNs/endpoints, role policies, operator paths, session capabilities, full security reviews and screenshots. **It does not sanitize the rest of the repository or its published history.** Owner review of those existing artifacts remains necessary.

| Evidence | Classification and scope |
|---|---|
| [Review provenance](review-provenance.json) | Official AWS Agent Toolkit skill used; 261 best practices reviewed, 14 consolidated findings; original hashes preserved, confidential contents omitted |
| [Claim ledger](claims.json) | Exact supported values and explicit unsupported claim flags |
| [Benchmark CSV](benchmark-summary.csv) | Six matched local cohorts: modeled write/read units, calls and latency trade-offs |
| [Local benchmark samples](local-benchmark.json) | 72 successful local workflows, 1,584 requests; local environments and timing limits |
| [Sample route accounting](sample-route-accounting.csv) | Generated-state GET writes 20 → 1 modeled units; reads 5 → 5 |
| [Initialization](local-initialization.json) | Separate local Docker/Python 3.12 experiment; import work deferred into first compute |
| [Regressions](regression-results.json) | 188 backend passes/13 existing skips per image; 50 frontend passes; saved runs |
| [Final AWS functionality](live-functional-results.json) | Successful release, nine identities preserved, one bounded v2/legacy workflow; no capacity/cold-start reliability claim |
| [Final request ledger](live-request-ledger.json) | Actual final-phase HTTP status/timing; paths normalized, no tokens/headers/payloads |
| [Source provenance](source-provenance.json) | Authentic source hashes and private preservation archive hash |
| [Reproduction](reproduction.md) | Local-only commands and measurement boundaries |

The 72.03% and 95% results are **modeled DynamoDB write consumption**, not measured AWS consumed capacity or billing savings. Yard economics are fictional. The final live workflow and its 3.64-second request are actual bounded observations; repeated cold-start reliability is unproven.

For publication, use only this directory or the separately prepared curated ZIP after owner review. No publication, Git commit/push, history rewrite, visibility change, evidence deletion or new cloud operation was performed during submission preparation. Original evidence remains private and unchanged; archive hashes are in the source manifest.
