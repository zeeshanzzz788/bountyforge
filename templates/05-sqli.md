# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | Critical |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-89 |
| Weakness | SQL Injection |

## Summary

User input is concatenated into a SQL query, allowing an attacker to alter query logic and potentially read/modify database contents.

## Impact

- Full database read (PII, credentials hashes)
- Data modification or deletion
- Possible RCE via DB features in worst cases

## Steps to reproduce

1. Identify injectable parameter (search, sort, filter, id).
2. Use safe detection: timing/boolean/error differentials (per program rules).
3. Confirm with minimal proof (e.g., boolean difference) — avoid destructive payloads.
4. Document exact parameter and evidence.

## Proof of concept

```http
GET /api/items?sort=name;(select/**/1)-- HTTP/1.1
Host: {{ASSET}}
```

Use only non-destructive demonstration aligned with program policy.

## Root cause

Dynamic SQL built from unsanitized input; lack of parameterized queries.

## Remediation

1. Parameterized queries / prepared statements everywhere.
2. ORM safe APIs; avoid raw string SQL.
3. Least-privilege DB user; disable dangerous routines.
4. WAF as defense-in-depth only, not primary fix.

## References

- OWASP SQL Injection Prevention Cheat Sheet
- CWE-89
