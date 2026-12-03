# Kali verification · Auditable fulfillment

**Completed on Kali Linux, December 3, 2026.** The analyst reported the expected results for M6-01 through M6-06 on `127.0.0.1:5052`. Three sanitized screenshots were retained. The test-session commit is unverified. [Supplied index](../../evidence/manual/milestone-6/evidence-index.csv) · [Evidence captions](../../evidence/manual/milestone-6/README.md)

| Case | Manual result | Retained evidence and limits |
|---|---|---|
| M6-01 · Authorized shipment | Operations shipped VC-1001. The POST returned 303 and redirected to the queue. | [Burp response](../../evidence/manual/milestone-6/M6-01-authorized-shipment-303-redacted.webp). M6-06 independently shows the persisted transition. |
| M6-02 · Duplicate shipment | Analyst reported 409 and the original event retained. | No dedicated replay response or paired before/after query. |
| M6-03 · Customer shipment | Analyst reported 403 and VC-1002 still processing with no shipment event. | No dedicated customer POST capture or query showing the VC-1002 order row. |
| M6-04 · Customer and guest history | Analyst reported 403 for the customer and 401 when signed out. | No dedicated captures of either denial. |
| M6-05 · Administrator history | Queue and both per-order history GETs returned 200. Analyst reported the expected event for VC-1001 and empty history for VC-1002. | [Burp queue response and history list](../../evidence/manual/milestone-6/M6-05-admin-queue-200-redacted.webp). The selected response is the queue. The per-order bodies are outside the capture. |
| M6-06 · Persisted attribution | Read-only SQLite join returned one row for VC-1001. Event 1 records actor 3 (`ops@example.test`), processing → shipped at `2026-12-03T19:24:57.892Z`. | [SQLite output](../../evidence/manual/milestone-6/M6-06-sqlite-actor-attribution.webp). The query selects event states and joins the actor and order. The comparison with the history page is analyst-reported. |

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

## Verification procedure used as the checklist

1. As Operations, ship VC-1001 once and record the redirect and audit row.
2. Repeat that submission in the same session and compare the event ID, actor and time.
3. As Avery, attempt shipment of the still-processing VC-1002. Compare order and event state.
4. Read VC-1001 history as Avery and again signed out. Record each denial.
5. As Operations, open both orders’ histories from the queue. Compare the populated and empty views.
6. Compare the read-only SQLite result with the original shipment and the administrator history.

The setup and comparison query above describe the planned procedure. The retained M6-06 image shows the analyst’s event-to-order-to-user join; orders without events do not appear in that query.
