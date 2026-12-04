# Milestone 6: Kali manual evidence

## Provenance

The tester supplied three original screenshots from a Kali Linux/Burp Suite/SQLite verification session on 3 December 2026. This package preserves their evidentiary content, adding opaque redaction blocks over session cookies and CSRF values. The unmodified originals were **not** included because they expose active authentication material.

**Application under test:** local Velora at `http://127.0.0.1:5052`. **PR:** [#6](https://github.com/Adeconcept/velora-appsec-devsecops/pull/6). The images do not themselves show the checkout commit SHA. If available, use the test-session commit from the analyst's terminal output, otherwise record it as unverified.

## Screenshots

- **M6-01-authorized-shipment-303-redacted.webp**: Burp Proxy History selected an administrator-context `POST /admin/orders/1/ship`; the response is **303 See Other** with Location `/admin/orders`. Session-cookie and CSRF values are fully redacted. This screenshot alone does not prove event persistence.
- **M6-05-admin-queue-200-redacted.webp**: Burp selected a `GET /admin/orders` response **200 OK**. The history list also contains 200 responses for both `/admin/orders/1/history` and `/admin/orders/2/history`. It does not show the history page body or actor details. Session cookie is redacted.
- **M6-06-sqlite-actor-attribution.webp**: A read-only SQLite join of `order_transition_events`, `orders`, and `users` returns one event: `event_id=1`, `reference=VC-1001`, `actor_id=3`, `actor_email=ops@example.test`, `previous_status=processing`, `new_status=shipped`, `occurred_at=2026-12-03T19:24:57.892Z`. The event timestamp corresponds to the shipment response's 19:24:57 UTC header. This is the strongest record demonstrating attributable state transition.

## Evidence limits

The user reported completing all planned manual checks. The provided images independently substantiate the successful shipment, admin queue/history GET status entries, and persisted actor/time record, **not** every planned negative case. M6-02 (repeat 409), M6-03 (customer 403), and M6-04 (customer/guest history 403/401) remain analyst-reported unless matching responses are attached. Neither these captures nor the query prove that a denied action left VC-1002 unchanged, that the historical event remained byte-for-byte identical after replay, or that the event is tamper-proof. These matters are separately addressed by targeted automated tests, not by inventing manual screenshots.

## Publication notes

Use the supplied evidence-index.csv as the authoritative mapping. Link only actual files in Markdown. Keep this evidence separate from CI test results. Confirm no secrets are present before merging. Revoke the synthetic session used during testing.
