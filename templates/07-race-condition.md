# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | Medium–Critical |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-362 |
| Weakness | Race Condition / TOCTOU |

## Summary

Concurrent requests exploit a time-of-check/time-of-use gap, allowing double-spend of one-time benefits (coupons, balance, invites, limits).

## Impact

- Economic loss (double redeem, unlimited trials)
- Inventory / quota bypass
- Privilege grants beyond intended limits

## Steps to reproduce

1. Identify single-use or balance-gated action.
2. Prepare N parallel requests with same token/session (Burp Turbo Intruder / race tooling).
3. Fire concurrently once condition is valid.
4. Observe multiple successful applications.

## Proof of concept

Describe tooling + concurrency count + successful duplicate outcomes. Attach logs showing multiple 200s for one coupon.

## Root cause

Non-atomic check-then-act; missing DB constraints/locks/idempotency keys.

## Remediation

1. Atomic DB transactions + unique constraints.
2. Idempotency keys for redeem endpoints.
3. Row-level locks or optimistic versioning.
4. Server-side single-flight per user/resource.

## References

- CWE-362 Concurrent Execution using Shared Resource with Improper Synchronization
