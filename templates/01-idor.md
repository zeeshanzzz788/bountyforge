# {{TITLE}}

| Field | Value |
|-------|-------|
| Program | {{PROGRAM}} |
| Asset | {{ASSET}} |
| Date | {{DATE}} |
| Severity (suggested) | High (context-dependent) |
| CVSS 3.1 | {{CVSS}} |
| CWE | CWE-639 / CWE-284 |
| Weakness | Insecure Direct Object Reference / Broken Object Level Authorization |

## Summary

An authenticated user can access or modify another user's object by changing an identifier (ID, UUID, filename, order number) without proper authorization checks.

## Impact

- Read or modify other users' data
- Possible account takeover if object is session/password reset related
- Bulk enumeration if IDs are predictable

## Steps to reproduce

1. Create/login as **User A** and create object `id=A` (note identifier).
2. Login as **User B** (or use B's session token).
3. Replay User A request but keep B's auth; change object id to `A`.
4. Observe successful access/modify of User A's object.

## Proof of concept

```http
GET /api/v1/orders/ORDER_ID_OF_VICTIM HTTP/1.1
Host: {{ASSET}}
Authorization: Bearer <attacker_token>
```

Expected: 403/404. Actual: 200 with victim data.

## Root cause

Missing server-side authorization comparing object owner to session subject. Client-side hiding is not a control.

## Remediation

1. Enforce object-level authorization on every read/write.
2. Prefer opaque IDs + ownership checks; avoid trusting client-supplied ownership fields.
3. Add regression tests for cross-user access.
4. Rate-limit enumeration of sequential IDs; log authz failures.

## References

- OWASP API1:2023 Broken Object Level Authorization
- CWE-639 Authorization Bypass Through User-Controlled Key
