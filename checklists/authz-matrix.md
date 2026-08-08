# Authorization test matrix

For each sensitive object type (order, document, message, invoice…):

| Action | Unauth | User A on own | User A on B's | Low role on admin |
|--------|--------|---------------|---------------|-------------------|
| List | | | | |
| Read by id | | | | |
| Create | | | | |
| Update | | | | |
| Delete | | | | |
| Export | | | | |
| Share / ACL change | | | | |

Mark cells: **OK** / **FAIL** / **N/A**

## Vertical privilege
- [ ] User → admin endpoints
- [ ] Feature flags client-only?
- [ ] Hidden UI vs enforced API

## Horizontal privilege
- [ ] Sequential IDs
- [ ] UUID leakage in emails/JS
- [ ] Predictable share tokens
