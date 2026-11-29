# Live inspection — November 29, 2026
CONFIDENTIAL. Run20261129T125342Z-d7q4. Identifiers/credential values intentionally omitted. These results are from this run, not the October artifacts.

## Verified live observations
- Official AWS MCP STS GetCallerIdentity succeeded. Authentication/connectivity works. No credential material was read or persisted.
- The public API's stateless /api/health URL, obtained from existing deployment documentation, displayed `{"message":"Internal Server Error"}` when opened in the browser during this investigation. No authenticated session creation, GET state/plans, solve, reset or other workload mutation was executed. This is a current readiness blocker, not a measured benchmark result. HTTP headers/status were not captured; report the observed response body rather than inventing a status/timing.
- In current source, health returns before DynamoStore access (backend/app/cloud_handler.py:83-86). Therefore this health failure does not prove DynamoDB throttling. Routing, Lambda initialization/image, permissions, integration and project status are unresolved possibilities, not findings of cause.

## Read authorization limits
The configured dry-stock connection authenticated as an operator principal. Broad discovery and targeted reads were denied by identity-policy authorization. Attempts were not retried under other profiles or identities.

| Read API | Scope attempted | Result |
|---|---|---|
| freetier:GetAccountPlanState | Project plan | AccessDeniedException |
| cloudformation:DescribeStacks (broad and named) | Selected Region, known application stack | AccessDenied |
| cloudformation:ListStackResources | Known stack | AccessDenied |
| cloudformation:GetTemplate | Known stack, Processed | AccessDenied |
| lambda:GetFunctionConfiguration | Known application function | AccessDeniedException |
| dynamodb:DescribeTable | Known session table | AccessDeniedException |
| logs:DescribeLogGroups | Application prefix, ap-south-1 and us-east-1 | AccessDeniedException |
| wafv2:ListWebACLs | Regional ap-south-1, global CloudFront scope us-east-1 | AccessDeniedException |
| cloudwatch:DescribeAlarms | Application prefix, ap-south-1 | AccessDenied |
| cloudtrail:DescribeTrails | ap-south-1 | AccessDeniedException |

AWS MCP api_calls records confirmed each attempted API; a script transport success was never treated as success of denied nested calls. One run_script attempt was rejected before dispatch for a blocked Python helper; its corrected attempt produced the read-denial evidence above. No resource changes resulted.

## What remains unverified
Current deployed code digest/template; table billing/capacity/PITR/TTL; Lambda duration/cold starts/memory/timeout/concurrency; API routes/authorization/throttles; actual IAM policies; S3/CloudFront configuration; alarms/traces/log/audit controls; paid-plan/spend-limit status; source-versus-live infrastructure drift. Historical snapshots are not substitutes for these reads.

Repository/historical differences are documented separately. Before any approved benchmark or release, the owner should confirm selected Region in AWS Settings > View all projects > Overview > Additional Info > Region, and plan/spend status in AWS Settings > Billing, then arrange read access through an already approved route. This investigation did not alter IAM or billing. Do not attribute these explicit policy denials to a spend pause.
