# Kali verification · Auditable fulfillment

**Status: pending for every case.** The expected outcomes below are acceptance criteria. Record the observed commit, request path, HTTP status, state and interpretation after testing. Use only a fresh local synthetic database. The steps assume the fresh seed assigns orders 1 and 2 to VC-1001 and VC-1002.

## Setup

In Kali, use an available Python 3 interpreter compatible with the pinned packages. Use separate Firefox sessions for Operations and Avery. Run Burp on loopback and use its HTTP history to observe the local traffic. Keep session cookies, form tokens, passwords and hashes outside the evidence captures.

```sh
lab=$(mktemp -d)
git clone --branch feature/milestone-6-fulfillment-audit --single-branch https://github.com/Adeconcept/velora-appsec-devsecops.git "$lab/velora"
cd "$lab/velora"
git rev-parse HEAD
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m flask --app velora init-db
python -m flask --app velora seed-demo
python -m flask --app velora seed-accounts
python -m flask --app velora run --host 127.0.0.1 --port 5052
```

Set new synthetic passwords at the hidden prompts. Open `http://127.0.0.1:5052/login`. In a second terminal in the same checkout, run this read-only query before the first case and after each write attempt. It lists every seeded order even when no event exists.

```sh
sqlite3 -readonly -header -column instance/catalog.sqlite <<'SQL'
SELECT o.id, o.reference, o.status, e.id AS event_id, e.actor_id, e.event_type,
       e.previous_status, e.new_status, e.occurred_at
FROM orders AS o
LEFT JOIN order_transition_events AS e ON e.order_id = o.id
ORDER BY o.id, e.id;
SELECT id AS expected_actor_id FROM users WHERE email = 'ops@example.test';
SQL
```

## Manual worksheet

Use the proposed caption only if the capture actually shows the stated result. Record discrepancies as observed. The admin shipment check must start with VC-1001 processing and zero recorded events.

| ID | Action | Expected HTTP and persisted state | Proposed filename and caption |
|---|---|---|---|
| M6-01 | Sign in as Operations. Open **Manage fulfillment** and mark VC-1001 shipped once. Inspect the POST in Burp and run the query. | POST to `/admin/orders/1/ship` returns 303. Order 1 is shipped with exactly one shipment event. Its actor matches the Operations account ID, statuses are processing → shipped and the timestamp ends in Z. Record the event ID and time. | `M6-01-authorized-shipment.png` · Shipment redirect and first recorded event. |
| M6-02 | In the same Operations session, repeat that shipment submission once in Repeater while the session and its form token are valid. Run the query again. | 409. Same shipped order and single event, including its original ID, actor and time. | `M6-02-repeat-conflict.png` · Duplicate action rejected and original event retained. |
| M6-03 | Use Avery's separate signed-in session to submit a customer-context POST to `/admin/orders/2/ship` in Repeater. Use Avery's own valid profile form token. Confirm Avery can load her profile in that session. Run the query. | 403. VC-1002 stays processing with zero events. A 401 indicates a session setup problem. | `M6-03-customer-shipment-denied.png` · Recognized customer denied on a processing order. |
| M6-04 | As Avery, open `/admin/orders/1/history`. Repeat in a fresh signed-out session. | 403 for Avery and 401 signed out. Neither response contains an event record. | `M6-04-history-access.png` · Restricted history responses for the two identities. |
| M6-05 | As Operations, follow **View history for VC-1001** from the queue. Then open the history for VC-1002. | Both GETs return 200. VC-1001 displays the event. VC-1002 displays an empty history. | `M6-05-admin-history.png` · Per-order administrator view with the event ID, actor and UTC time. |
| M6-06 | Run the read-only query once more and compare it with M6-01 and the history page. | Order 1 is shipped with the same single event. Order 2 is processing with no event. The actor ID matches Operations. | `M6-06-database-postconditions.png` · Final order and event rows compared with the authorized actor. |

For a screenshot containing HTTP evidence, include the method, path and status and crop request headers and bodies. Use a second sanitized excerpt if one image cannot show both the response and database state. Stop the disposable server with Ctrl-C when finished.
