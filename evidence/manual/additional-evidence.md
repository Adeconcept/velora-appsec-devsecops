# Additional Velora manual assessment evidence, 2 December 2026

Target: local Flask storefront, `http://127.0.0.1:5050`. Analyst-reported assessed baseline: `b01e77e5e0af69fb2fe58a38cd14dc22ac7e8d5a`. Tool: Burp Suite Repeater in Kali Linux, Python 3.14.8.

These are crops of the **original user-supplied screenshots**. Cropping removes unused screen area; request and response content were not generated or modified. Cookie and CSRF values appear already masked with dashes in the source screenshots. Review all pixels again before public upload.

## AS-010-E02, duplicate-shipment-409.png

- Visible request: `POST /admin/orders/2/ship`.
- Visible response: `HTTP/1.1 409 CONFLICT`.
- **Conclusion supported by image:** A request to ship order 2 was rejected as a conflict. The analyst reports that the first request returned 303 and the second 409. This screenshot alone does not establish that the first request succeeded or the persisted state. Verify through a fresh order read or SQLite.
- Caption: "A repeat shipment request for order 2 returned HTTP 409, consistent with the server's conditional processing-to-shipped state transition. The prior 303 and final state are separately recorded analyst observations."

## SM-001, public-catalog-altered-cookie-200.png

- Visible request: `GET /?q=Pocket+Ruler`, with an SQL-like string in the `velora_session` cookie value.
- Visible response: `HTTP/1.1 200 OK` with the public catalog HTML.
- **Conclusion supported by image:** The public catalog remains accessible when the cookie has been altered. This is neither proof of SQL injection nor cookie hijacking. The SQL-like input is in the Cookie header, **not in the catalog `q` query parameter**.
- Caption: "The public catalog returned HTTP 200 despite an altered session cookie. Unlike protected routes, this endpoint is intentionally available to unauthenticated visitors; the observation is expected and does not demonstrate token theft or injection."

## Evidence still missing or narrative-only

- A saved response showing the initial successful shipment `303` and a fresh `GET /admin/orders` or SQLite row confirming the final `shipped` status for VC-1002.
- Raw Burp excerpts for SQL search inputs `q=' OR 1=1 --` and `q=%` if independently reviewable manual AS-007 evidence is required.
- Screenshots for AS-011 error/validation and AS-012 cookie/cache header observations. These can remain analyst-reported with separate automated regression evidence.
- Exact timed *manual* idle cutoff is not necessary because the 899s/900s boundary is already verified with automated regression tests.

Do **not** put these screenshots in AS-007 as SQL-injection test evidence. Do not mark an unobserved positive control as screenshot-verified.
