# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | Low–High (data dependent) |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-200 |
| Weakness | Information Exposure |

## Summary

Sensitive information (PII, secrets, stack traces, internal hosts, tokens) is exposed to unauthorized parties via responses, backups, or verbose errors.

## Impact

Depends on data: credential theft, targeted phishing, further exploitation, privacy violations.

## Steps to reproduce

1. Trigger error/debug path or access misconfigured resource.
2. Capture response containing sensitive data.
3. Confirm data is not intended for the current role.
4. Redact real secrets in the report; describe class of data.

## Proof of concept

```http
GET /path HTTP/1.1
Host: {{ASSET}}
```

Response snippet (redacted): shows stack trace / API key prefix / internal IP…

## Root cause

Verbose errors in production; missing access control on debug endpoints; secrets in client bundles.

## Remediation

1. Generic errors to clients; detailed logs server-side only.
2. Secret scanning in CI; rotate exposed credentials.
3. Disable debug endpoints in production.
4. Review backup/object storage ACLs.

## References

- CWE-200
- OWASP A01/A05 as applicable
