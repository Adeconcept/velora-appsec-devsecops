# Fulfillment auditability and transaction integrity

I could see that an order was shipped, but the original order record could tell me neither who authorized the shipment nor when it happened. That matters when an operator needs to investigate a disputed change. In the completed local verification, Burp showed the authorized shipment returning **303**. My read-only SQLite join returned event **1** for **VC-1001**, attributed to account **3** (`ops@example.test`), from processing to shipped at `2026-12-03T19:24:57.892Z`. [Shipment capture](../evidence/manual/milestone-6/M6-01-authorized-shipment-303-redacted.webp) · [SQLite result](../evidence/manual/milestone-6/M6-06-sqlite-actor-attribution.webp)

## Why the transaction matters

I wanted a disputed shipment to have its own attributable record. Two columns on the order could answer a current-state query. A dedicated event table also preserves the individual transition. Both writes must succeed together, so the shipment handler commits the conditional order update and event insertion in one SQLite transaction. The server-side session identifies the actor, the insert rechecks the admin role and SQLite supplies UTC time. A unique order/event-type key limits each order to one shipment event. [Architecture decision](../docs/decisions/fulfillment-audit.md) · [Shipment handler](../velora/accounts.py) · [Schema](../velora/schema.sql)

| Automated scenario | HTTP and database outcome |
|---|---|
| Duplicate and competing requests | A repeat returned 409. Two concurrent requests produced one 303, one 409 and one event. |
| Unauthorized requests and CSRF | Customer and anonymous shipment attempts returned 403 and 401. Invalid or missing form tokens returned 400. These requests created no successful event. |
| Audit insert failure | An injected failure returned 500, left the order processing and wrote zero events. A subsequent valid retry succeeded. |
| Upgrade of a populated database | Existing rows survived repeated initialization. Older shipped orders retained unknown historical attribution. |

I completed the six planned manual checks. The captures establish the shipment redirect, administrator queue and history response statuses, and the stored event above. I repeated the shipment and checked access as a customer and a signed-out visitor. I recorded those outcomes in the worksheet. The evidence package has no individual HTTP captures for those checks. The exact checkout used for the manual checks is unknown. The final fulfillment PR run passed 56 tests in 4.25s and all five required jobs. [Evidence index](../evidence/manual/milestone-6/evidence-index.csv) · [Technical report](../reports/milestone-6-fulfillment-auditability.md) · [Final fulfillment CI](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47188287688)

An event attributes an application action to an authenticated account. Shared credentials, host clock accuracy and direct database access limit that evidence. Physical dispatch requires a separate record.
