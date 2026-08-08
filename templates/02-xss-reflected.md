# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | Medium–High |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-79 |
| Weakness | Reflected Cross-Site Scripting |

## Summary

User-controlled input is reflected in the HTML response without proper encoding/CSP, allowing script execution in the victim's browser when they open a crafted URL.

## Impact

- Session theft (if cookies not HttpOnly) / action hijack
- Phishing via injected UI
- Account takeover in combination with other issues

## Steps to reproduce

1. Identify reflected parameter (search, error, redirect, etc.).
2. Submit a benign marker, confirm reflection in response body/context.
3. Craft context-appropriate payload (HTML attr / JS string / raw HTML).
4. Open crafted URL while authenticated as a test account; observe script execution.

## Proof of concept

```
https://{{ASSET}}/path?q=<payload>
```

Payload used (harmless alert / fetch to collaborator):

```html
"><svg onload=alert(document.domain)>
```

## Root cause

Untrusted data inserted into HTML without context-aware encoding; missing/weak CSP.

## Remediation

1. Context-aware output encoding (HTML, attr, JS, URL).
2. Prefer frameworks that auto-escape; avoid `innerHTML` with untrusted data.
3. Strict CSP (`default-src 'self'`; avoid `unsafe-inline`).
4. Cookie flags: `HttpOnly`, `Secure`, `SameSite`.

## References

- OWASP XSS Prevention Cheat Sheet
- CWE-79
