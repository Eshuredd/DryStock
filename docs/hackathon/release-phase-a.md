# Phase A release evidence — awaiting execution approval

Historical Phase A snapshot. The subsequent approved compatibility execution and real API legacy smoke are documented in [Phase B results](release-phase-b.md). Candidate execution remains separately gated.

November30,2026 IST. **Phase A completed; compatibility deployment has not been executed.** Application features remain frozen. No frontend release, IAM/billing/capacity/TTL/encryption/lifecycle change, resource addition/replacement/deletion or live DynamoDB benchmark occurred.

- Change set: `drystock-compat-20261129t192620z` on the existing application stack in ap-south-1.
- Status: **CREATE_COMPLETE / AVAILABLE**. The existing offline `sam/verify_image_changeset.py` passed.
- Intended deployment: compatibility image, creates v1 and understands v1/v2. Candidate remains published but undeployed.
- Current nine registered resource identities and running Lambda code/image are unchanged after preparation.
- Processed template differs only at `Resources.CloudFunction.Properties.Code.ImageUri`. CloudFormation lists CloudFunction.Code plus SAM Api.Body dependency reevaluation; the processed API Body is identical. Parameters, existing execution roles, table configuration, all other resources and metadata are unchanged. No new project or resource is created by this change set.
- Local cfn-lint1.53.3 passed with no diagnostics. Its installed executable launcher was silent/failing; the existing Python entry point succeeded without installation or template changes. Broad security review was reused as requested.

## Published artifacts and rollback retention

| Image | Immutable tag | Registry-returned digest |
|---|---|---|
| Compatibility | wa-compat-20261129t192620z | `sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1` |
| Candidate | wa-candidate-20261129t192620z | `sha256:841e73ea3325b0dde292590d7cf6b3510c58a6d6436c543c14c83ab66fdeedaf` |

Registry digests match the previously tested local artifacts. Both are single-image Docker v2 manifests for the tested Linux/amd64 images. Pre-publication inventory3; post-publication inventory5; all three original digests remain present. Under the owner-confirmed keep-five/any-tag policy, both new images and all originals remain retained with no competing pushes. Freeze additional pushes and preserve the compatibility digest for post-v2 rollback. No deletion or lifecycle-policy update was performed.

## Billing and approval scope

Owner confirms outstandingINR0.00, payments due0, November estimatedUSD0.02/Pending, no credits, refreshed November30 00:48:58IST. Runtime permissions boundary is None. This is owner evidence, not agent-queried billing.

Approved incremental deployment/smoke ceiling: **USD0.50**, excluding existing recurring infrastructure charges. The two-image full-month storage planning proxy remains **USD0.05719** before shared-layer reuse; it is not an invoice or a hard billing cap. Phase A ran no Lambda/API smoke, table data calls, paid cost queries or frontend operations. Actual billed incremental cost is not yet known; stop later phases if their projected incremental total exceeds the approval.

Only publication and compatibility change-set preparation were approved. Next required approval: execute this exact compatibility change set, verify health/resource preservation, exercise one fresh legacy session within the combined2session/2computation/30request allowance, and prepare/review the candidate change set. Candidate execution and rollback require their own explicit approval. No live capacity benefit is claimed; actual ReturnConsumedCapacity remains unavailable without an approved measurement route.

## Evidence handling

[Sanitized verification summary](evidence/release-phase-a/verified-summary.json), [verifier output](evidence/release-phase-a/verifier-output.txt), [owner approval](evidence/release-phase-a/owner-approval.json). Raw original/proposed templates, change-set/API responses, resource identifiers and image-push logs remain outside the repository in the private Phase A evidence directory. Their hashes are retained in the sanitized summary. No credentials, registry account identifiers or role ARNs are included here. No Git commit or push was performed by the agent.
