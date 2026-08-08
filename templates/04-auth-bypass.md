# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | High–Critical |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-287 / CWE-306 |
| Weakness | Authentication / Authorization Bypass |

## Summary

A protected action or resource can be accessed without valid authentication or with a lower-privilege role than required.

## Impact

- Unauthorized access to user or admin functions
- Data exposure or privilege escalation
- Full account/system compromise depending on endpoint

## Steps to reproduce

1. Capture a privileged request as a high-privilege user.
2. Replay without session cookie / with expired token / as low-priv user.
3. Try common bypasses: path normalization, method override, alternate API version, missing middleware on new route.
4. Document the successful unauthorized response.

## Proof of concept

```http
# Privileged endpoint without auth
GET /admin/users HTTP/1.1
Host: {{ASSET}}
```

## Root cause

Authn/authz middleware not applied consistently; trust of client-side role flags; flawed JWT validation.

## Remediation

1. Centralize authz; deny-by-default on all routes.
2. Validate tokens server-side (signature, exp, aud, iss).
3. Never trust client-supplied roles.
4. Regression tests for unauthenticated and vertical privilege cases.

## References

- OWASP A07:2021 Identification and Authentication Failures
