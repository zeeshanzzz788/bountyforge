# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | Medium–High |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-352 |
| Weakness | Cross-Site Request Forgery |

## Summary

State-changing requests rely only on session cookies and lack anti-CSRF tokens / SameSite protections, allowing a malicious site to trigger actions as the victim.

## Impact

- Unwanted actions: password change, email change, fund transfer, settings
- Account takeover if chained with email/password change

## Steps to reproduce

1. Identify state-changing endpoint (POST/PUT/DELETE) using cookie auth.
2. Confirm missing CSRF token validation and weak/missing SameSite.
3. Host minimal HTML form/fetch on external origin that submits the request.
4. Victim (test account) visits while logged in; action executes.

## Proof of concept

```html
<form action="https://{{ASSET}}/api/settings/email" method="POST">
  <input name="email" value="attacker@example.com" />
</form>
<script>document.forms[0].submit()</script>
```

## Root cause

No synchronizer token / double-submit cookie; cookies sent cross-site.

## Remediation

1. Anti-CSRF tokens on state-changing requests.
2. `SameSite=Lax` or `Strict` cookies; prefer non-cookie auth for APIs (Bearer).
3. Re-auth for sensitive actions (email/password).
4. Check `Origin`/`Referer` as defense-in-depth.

## References

- OWASP CSRF Prevention Cheat Sheet
