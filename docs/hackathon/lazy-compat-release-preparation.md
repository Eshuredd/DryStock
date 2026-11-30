# Final corrective compatibility release prepared

November 30, 2026 IST. **Verified and awaiting execution approval.** Only the tested corrected compatibility image was published; the corrected candidate remains local. No CloudFormation change set was executed and no API smoke request was sent.

Exact change set: **`drystock-lazy-compat-20261130t071143z`**, `CREATE_COMPLETE` / `AVAILABLE`, verified at **12:42:46 IST**.

Published immutable tag: `wa-lazy-compat-20261130t071143z`.

Registry-returned digest: `sha256:e51a6a7eec3ba19dac4643257bbe85d4b122d4fe5c51fb31c3756455a17c7204`. Docker push confirmation and ECR DescribeImages agree; the tag was bound to the exact locally tested image. This is a single Linux/amd64 image manifest, 285,935,661 reported registry bytes. The source commit is `2231c3a4a2a977a34bcc41fef42e65d7c7749718`; validated application source hashes and the image ID were rechecked without rebuilding or rerunning tests.

## Strict verification

The existing `sam/verify_image_changeset.py` passed against freshly retrieved processed templates and the exact change-set identifier. The **only processed-template difference is the Lambda image URI**.

| Listed resource | Action | Replacement | Interpretation |
|---|---|---|---|
| CloudFunction | Modify Code | False | Exact corrected compatibility image URI |
| Api | Modify Body | False | SAM dependency reevaluation; processed API Body is identical |

There are no additions, deletions, replacements, IAM property changes, table capacity/TTL/billing/encryption changes, runtime memory/timeout changes or frontend changes. All **nine existing resource identities**, stack parameters, execution/runtime roles and live runtime configuration remained unchanged during preparation. The current deployed image is still the previous compatibility image, with Lambda Active/Successful and CloudFormation UPDATE_COMPLETE; this is a deployment-state check, **not a new healthy API observation**.

IAM evidence establishes no permission change in the proposed release and unchanged role references. Existing owner-confirmed runtime grants remain the policy evidence; no fresh effective-policy audit or previously denied policy read was repeated. The processed-template equality protects other declared infrastructure settings; no new direct table drift audit was performed.

## Retention and budget

Fresh inventory started at five images and reached **six**, with all three originals and both earlier release images still present at verification. The owner accepted the identified automatic-expiry consequence. Under the owner-confirmed keep-five/any-tag/expire policy, this single push makes only the oldest original eligible; a later separately approved corrected-candidate push would make the two oldest originals eligible. Neither is the active application image or a required rollback target. Direct lifecycle-policy access was previously denied; consequences are calculated from fresh inventory and owner-attested policy, not an AWS policy preview.

Required existing compatibility rollback digest remains retained:
`sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1`.

The existing candidate digest remains retained:
`sha256:841e73ea3325b0dde292590d7cf6b3510c58a6d6436c543c14c83ab66fdeedaf`.

The old compatibility image is third newest after this publication and would be fourth newest after exactly two corrected publications. Freeze unrelated pushes. No image was manually deleted and no lifecycle policy was changed. The owner acceptance is limited to the two identified oldest originals; it is not general deletion permission.

The approved projection remains **USD 0.274381**, within **USD 0.50**, already allowing both corrected images and the full combined smoke envelope. Actual billing is unmeasured. Remaining smoke allowance is unchanged: **17 requests, one fresh session, one computation**. No live capacity measurement, AWS cold-start improvement or API recovery is claimed.

## Execution gate

Request approval to execute **`drystock-lazy-compat-20261130t071143z`** after fresh identity/change-set/digest/resource revalidation, verify CloudFormation/Lambda completion and perform **one bounded health request without retries**. Any unexpected failure stops the final corrective attempt; no further development or speculative fix is authorized, and submission preparation should use the verified local evidence. Manual rollback is not automatically authorized by approval of this change set.

If compatibility health passes, corrected candidate publication/preparation and its exact change-set execution remain separately approved steps. Do not publish the candidate now. The existing [minimal release plan](lazy-solver-validation.md) and December 1, 2026, 02:30 IST submission deadline remain in force.

[Sanitized verified change set](evidence/lazy-compat-preparation/verified-summary.json), [retention evidence](evidence/lazy-compat-preparation/retention.json) and [verifier result](evidence/lazy-compat-preparation/verifier.json) are preserved. Raw templates, push logs, identifiers and API responses stay outside the repository; their hashes are recorded. Existing official review, tests, benchmarks and prior release evidence are unchanged. No application code change, Git commit or Git push was performed in this preparation phase.
