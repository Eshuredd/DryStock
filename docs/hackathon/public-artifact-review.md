# Public artifact exposure review

November 29, 2026. Reviewed public GitHub commit `618b3e2f8aebc71840aaa6feb2dc0376ba66f6d7`, 310 tracked files and reachable local history (13 commits). Public visibility was confirmed using GitHub's unauthenticated repository API. No repository settings or history were changed.

## Findings requiring owner attention

**Medium: confidential architecture/security evidence is public.** The root `aws-well-architected-review-report.md`, `aws-well-architected-review-ledger/`, `docs/hackathon/findings.md:4`, and supporting review files explicitly carry confidential labels and describe security/reliability gaps. `docs/hackathon/evidence/implementation-baseline/official-review.zip` republishes the original review, including copies of those findings. Preserve the private evidence, but decide what is appropriate for the public hackathon submission.

**Medium: detailed deployment/IAM context is public.** Examples: `artifacts/cloud-update/lambda.json:4`, `artifacts/cloud-update/stack-after.json`, `artifacts/cloud-update/change-set.json`, and `sam/iam-review/runtime-policy.json:12`. Project identifiers, role/resource ARNs and infrastructure relationships are included. These identifiers are not authentication credentials, but the combined evidence reveals the deployment and security posture. Policy/trust examples and scripts also embed environment-specific identifiers.

**Low: local operator paths are public.** Examples: `AGENTS.md`, `README.md`, baseline/candidate `backend-check.json`, test logs and archived review provenance. They reveal the Windows user directory. Replace public copies with portable paths while preserving authentic originals privately.

**Informational: service endpoints are public.** API/CloudFront endpoints appear in deployment material and historical artifacts. Public application URLs may be intentional for the demo. Distinguish intentional demo links from unnecessary private infrastructure metadata.

The automated HEAD scan recorded 72 project-identifier matches, 76 ARN matches, 44 endpoint matches, 15 local-path matches and 172 confidential-label matches, including duplicate content inside the ZIP. These are occurrence counts, not counts of secrets, incidents or distinct resources. Values are omitted from this report and the sanitized evidence.

## Credential scan result and limits

**No credential/token pattern matches were detected** in the current tracked text or reachable historical text/ZIP blobs. Patterns covered AWS access-key IDs, assigned AWS secret/session credentials, private keys, GitHub tokens, OpenAI-shaped keys, JWTs, signed AWS query credentials and persisted 43-character bearer capabilities. No values were printed or persisted by the scanner.

This is a pattern-based check, not proof that no secret exists. Binary screenshots/media were not OCR-scanned; arbitrary passwords, unknown token formats, external forks/caches, unreachable Git objects and GitHub's private secret-scanning alerts are outside this check. The owner should review GitHub's security alerts and the public media before submission. No credential rotation is recommended solely because an AWS project identifier/ARN is public; any actual credential found later needs separate incident handling.

## Required owner decision

Choose a curated public submission set containing application code, fictional fixtures, sanitized benchmark evidence and official-skill provenance. Keep full security reviews, raw infrastructure exports and the original archive private unless their publication is explicitly accepted. Preserve authentic originals and hashes privately before redaction.

Making the repository temporarily private, removing/redacting files, creating a curated submission repository, or rewriting published history all need owner authorization. Adding ignore rules or deleting a file in a later commit does not remove its existing public history or downloaded copies. None of those actions was performed here; no new commit or push occurred.

Sanitized file/line/category evidence: [public-artifact-scan.json](evidence/readiness/public-artifact-scan.json). It intentionally omits matched values and unrelated local profile metadata.
