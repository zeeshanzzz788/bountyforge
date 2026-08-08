# Web / API recon checklist (authorized targets only)

## Scope first
- [ ] Confirm in-scope domains, wildcards, exclusions
- [ ] Note rate limits and safe-harbor rules
- [ ] Identify out-of-scope (3rd party, DoS, social eng)

## Mapping
- [ ] Subdomains (passive first: CT logs, archives)
- [ ] Live hosts + tech fingerprint
- [ ] API docs (Swagger/OpenAPI/GraphQL introspection if exposed)
- [ ] Mobile app traffic (if in scope) — API hosts
- [ ] Interesting paths: `/api`, `/v1`, `/graphql`, `/admin`, `/internal`, `/debug`

## Auth surface
- [ ] Register / login / OAuth / SSO / magic links
- [ ] Password reset + email change flows
- [ ] JWT / session cookie flags
- [ ] Role matrix (user / staff / admin)

## High-value tests
- [ ] BOLA/IDOR on every object ID
- [ ] Mass assignment on profile/update
- [ ] SSRF on URL-fetch features
- [ ] Race on redeem/pay/invite
- [ ] CSRF on cookie-auth state changes
- [ ] XSS on all reflected params + stored fields
- [ ] File upload content-type / path issues
- [ ] Rate limit on auth endpoints

## Evidence hygiene
- [ ] Redact tokens/PII in screenshots
- [ ] Minimal PoC only
- [ ] Cleanup created test data
