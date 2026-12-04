# Who shipped this order?

In Milestone 3, the analyst could verify that an order was shipped, but the application could not say which administrator changed it or when. This mattered for mistaken or disputed fulfillment. Milestone 6 records exactly one event for a successful processing-to-shipped transition through the application. An operator can now look up the account, order, old and new states, event type and UTC time together. [Historical assessment](security-assessment.md) · [Architecture decision](../docs/decisions/fulfillment-audit.md)

## Baseline and decision

At the merged Milestone 5 revision `556e24d66d839bae7c0ea6774f20092b2f3b017d`, a clean pinned Python 3.12.14 environment passed pip check and **52 tests in 3.22s**. A local Operations login and shipment on a fresh synthetic fixture returned 303 and left VC-1001 shipped. The database had five tables and no event table. Its order held only the reference, owner, placement date, current status and ID. Neither a customer ID nor a placement date attributes a shipment. [Baseline shipment handler](https://github.com/Adeconcept/velora-appsec-devsecops/blob/556e24d/velora/accounts.py) · [Baseline schema](../tests/fixtures/milestone_5_schema.sql)

Adding shipped-by and shipped-at columns would be sufficient for one current-state lookup. The event table preserves a discrete transition and allows future event types to be reviewed without replacing earlier attribution. It adds a second write and requires both writes to commit together. [Schema](../velora/schema.sql)

## Trust boundaries and transaction

1. The browser supplies the target order and a CSRF token. The existing access guard resolves the opaque cookie to a live server-side session and joins its user to the current role. Only an administrator can reach the shipment action. Missing or invalid CSRF returns 400.
2. On one SQLite connection, a conditional UPDATE can change only a processing order to shipped. No matching order yields 404. An existing order already shipped yields 409. No successful event is written on either path.
3. While the writer holds the database lock, the INSERT selects the acting user by the authenticated session user ID and rechecks the admin role. SQL supplies the transition and event type. SQLite assigns the event ID and UTC timestamp. Client actor, role, time and status fields cannot supply audit values. The request returns 303 only after the transaction commits. An insertion error or lost admin role rolls the order change back.
4. Foreign keys retain the order and user references. Fixed-value constraints describe the one supported transition. The unique index on (order_id, event_type) enforces one shipment and supports per-order lookup. There are no application edit or delete routes for events. The admin-only history page selects only the order reference and event fields, uses the existing no-store response policy and renders no form or session data. [Access policy](../velora/access.py) · [Transaction and history query](../velora/accounts.py) · [History template](../velora/templates/fulfillment_history.html)

## Upgrade and verification

For a fresh database, use the normal README setup. For an existing Milestone 5 database, stop the local server, take a private backup, install the new code, run `python -m flask --app velora init-db` and restart. For example, from the repository root with the app stopped, run the following before upgrading. Keep the backup private because it contains account hashes and session records.

```sh
backup_dir=$(mktemp -d)
sqlite3 instance/catalog.sqlite ".backup '$backup_dir/catalog-before-m6.sqlite'"
sqlite3 -readonly "$backup_dir/catalog-before-m6.sqlite" 'PRAGMA integrity_check;'
```

The check should return `ok`. Initialization adds the table and its unique index without reseeding data. On a SQLite backup of the genuine baseline fixture described above, two runs of `init-db` preserved every value in three users, three products, two orders, two line items and one session. VC-1001 remained shipped and VC-1002 processing. The new history was empty and `PRAGMA foreign_key_check` returned no violations. An old shipped order stays unattributed. Repeated initialization is safe. Avoid reverting a live writer to the older application because it can still ship without appending an event.

**Measured change.** The earlier successful shipment left zero stored transition records. With Milestone 6, an authorized shipment yields one row identifying the acting admin account and the UTC time. A repeat yields 409 with the same event. Two competing local sessions yield one 303, one 409 and one event. An injected event-insertion failure yields 500, a processing order and zero events. A subsequent valid retry succeeds.

On Python 3.12.14 with pytest 9.0.3, `python -m pytest -q` returned **56 passed in 3.55s**. Four added cases and expanded assertions in existing cases cover the new contract. The full pytest suite checks spoofed fields using a second administrator, forbidden reads and writes, CSRF failures, current-role enforcement, event privacy, server UTC time, and independent persisted-state reads. The migration regression opens a copy of a populated fixture using the frozen Milestone 5 schema, runs initialization twice and compares all prior rows. The tests also retain the existing authentication, session, CSP and catalog contracts. [HTTP and transaction tests](../tests/test_accounts.py) · [Migration regression](../tests/test_audit_upgrade.py)

On implementation head `3769620f7d6ee00f516ea53e9fc9f2d5a10dc798`, the GitHub-hosted regression job recorded **56 passed in 4.69s**. All five required jobs passed, including the Python dependency audit, PR dependency review, Python CodeQL and passive catalog scan. [Workflow run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47182508658) · [Hosted regression results](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47182508658/job/144525368292) · [Public catalog scan](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47182508658/job/144525367860)

## Manual verification · December 3, 2026

The analyst completed all six checks on the local Kali fixture. Burp recorded `POST /admin/orders/1/ship` returning **303 See Other** with `Location: /admin/orders`. A separate read-only SQLite join returned the following persisted event. Its UTC timestamp falls within the second shown in the HTTP response’s Date header. [Shipment response](../evidence/manual/milestone-6/M6-01-authorized-shipment-303-redacted.webp) · [SQLite result](../evidence/manual/milestone-6/M6-06-sqlite-actor-attribution.webp)

| Order | Event ID | Actor ID | Actor account | Previous status | New status | UTC timestamp |
|---|---:|---:|---|---|---|---|
| VC-1001 | 1 | 3 | `ops@example.test` | processing | shipped | `2026-12-03T19:24:57.892Z` |

The administrator queue capture shows a **200 OK** on `GET /admin/orders`. Its Burp history lists 200 responses for both per-order history URLs. The analyst reported that their contents matched the expected populated and empty histories. Neither history page body appears in the capture. [Queue and history statuses](../evidence/manual/milestone-6/M6-05-admin-queue-200-redacted.webp)

The analyst also reported the expected duplicate-shipment conflict (409), customer shipment denial (403), and customer and signed-out history denials (403 and 401). These cases have no dedicated HTTP captures in the package. The SQLite result shows one joined event at inspection time. The unchanged order state after individual denied requests is analyst-reported. The exact manual checkout SHA was not supplied. Automated authorization, concurrency, rollback and migration evidence remains tied to the CI revision above. The passive scan exercised only public catalog routes. [Completed worksheet](../docs/assessment/milestone-6-manual.md) · [Evidence index](../evidence/manual/milestone-6/evidence-index.csv) · [Screenshot captions](../evidence/manual/milestone-6/README.md)

## Operational limits

SQLite serializes writers in this local single-host design. The two-client test establishes the observed result under that contention level. Longer lock contention, clock accuracy, backup protection, retention and monitoring need operational ownership. Events identify an authenticated account, which may be shared or compromised. Direct database and filesystem access can change the evidence. The event records a local application decision and supplies no independent confirmation of physical dispatch, fraud detection or regulatory compliance.
