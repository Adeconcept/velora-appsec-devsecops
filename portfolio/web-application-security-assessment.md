# Web application security assessment

A customer's order reference appears in a URL. To test whether the purchase was private, I needed a known order, its owner and a second customer. Morgan received 200 for her order. Avery received 404 for the same order, and the denied response contained none of Morgan's private details. The order query binds the requested identifier and the customer ID from the server-side session. [Manual comparison](../reports/manual-security-validation.md) · [Order query](../velora/accounts.py)

## What I tested

I used Burp Repeater with separate customer and Operations sessions. I compared authorized and denied responses, used Autorize as a second view of authorization behavior and checked SQLite when the response alone could not show whether a write happened. I exercised 11 of the 12 planned cases. The login abuse case, AS-009, was verified by pytest. [Test register](../docs/assessment/test-plan.md) · [Selected ASVS requirements](../docs/assessment/asvs-traceability.csv)

| Boundary | Observation and evidence limit |
|---|---|
| Administrator functions | Operations opened the queue. Morgan's queue read and shipment attempt returned 403. VC-1002 remained processing in the denied-action test. |
| Profile fields | The modified profile update returned 303. I checked the role, email and order ownership afterward. They were unchanged. The ordinary update's original status is unknown. |
| Session and CSRF | I recorded 401 when replaying a profile read after logout, and 400 for missing and invalid profile form tokens. The evidence register identifies excluded or incomplete captures. The exact idle-time boundary comes from pytest. |
| HTML encoding | The raw catalog and stored-profile responses escaped a harmless marker in the tested attributes. Firefox displayed the value as text. |

No exploitable vulnerability was confirmed in those comparisons. Source review did identify an accountability gap. I could verify the order state after an authorized shipment, but the original database could not identify the operator or shipment time. That became the [fulfillment auditability workstream](fulfillment-auditability.md).

[Technical assessment](../reports/security-assessment.md) · [Sanitized evidence and missing captures](../evidence/manual/README.md) · [Threat model](../docs/assessment/threat-model.md)
