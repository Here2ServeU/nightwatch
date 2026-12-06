# Runbook: vulnerable image running

## When Trivy reports critical or high vulnerabilities in a running image
This is not an active attack. It is a door left unlocked.

## Respond
1. Is there a fixed version? Trivy runs with `ignoreUnfixed`, so yes.
2. Bump the base image or library, rebuild, and let CI scan and sign it.
3. For a critical issue in an internet-facing workload, approve the recommended rollback to the last clean image, or scale down until patched.
