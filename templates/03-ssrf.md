# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | High–Critical |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-918 |
| Weakness | Server-Side Request Forgery |

## Summary

The application fetches a user-supplied URL/host on the server side without sufficient allowlisting, enabling access to internal services or cloud metadata.

## Impact

- Internal network scan / access to admin panels
- Cloud credential theft via metadata endpoints (169.254.169.254)
- Pivot to internal APIs

## Steps to reproduce

1. Locate feature that accepts URL/host (webhook, import, preview, PDF render).
2. Point to a controlled collaborator (Burp Collaborator / interactsh).
3. Confirm server-side DNS/HTTP hit.
4. Attempt restricted targets (metadata IP, localhost, internal host) per program rules.

## Proof of concept

```http
POST /api/fetch HTTP/1.1
Host: {{ASSET}}
Content-Type: application/json

{"url":"http://<collaborator>/ssrf-probe"}
```

## Root cause

User input influences server-side request destination without allowlist and network egress controls.

## Remediation

1. Allowlist schemes/hosts; block link-local, loopback, private ranges.
2. Resolve DNS and validate final IP after redirects; disable or carefully handle redirects.
3. Use dedicated egress proxy with deny-by-default.
4. IMDSv2 / block metadata from app network.

## References

- OWASP SSRF Prevention Cheat Sheet
- CWE-918
