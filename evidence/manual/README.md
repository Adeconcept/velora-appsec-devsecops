# Evidence register | Velora Milestone 3

This folder contains **sanitized excerpts created from the supplied Burp/Firefox/SQLite screenshots**. The screenshots are cropped to remove bearer-cookie values, CSRF hidden inputs and form-token values. They are not raw HTTP logs. The original source images should remain private. All screenshots are derived from locally authorized synthetic application testing at revision b01e77e.

**How to review:** Open [manual-security-validation.md](../../reports/manual-security-validation.md) for the corresponding request, actor, observed result, business risk, conclusion and inline screenshot. [evidence-index.csv](evidence-index.csv) lists every supplied and missing artifact and its significance.

## Published excerpts

| Evidence file | What it shows | Limitation |
|---|---|---|
| [AS-002-E01a-avery-own-200.png](screenshots/AS-002-E01a-avery-own-200.png) | AS-002: Avery reads own order, HTTP 200 | Screenshot excerpt, credentials not included in extracted image |
| [AS-002-E01b-morgan-own-200.png](screenshots/AS-002-E01b-morgan-own-200.png) | AS-002: Morgan reads own order, HTTP 200 | Screenshot excerpt, credentials not included in extracted image |
| [AS-002-E02-cross-owner-404.png](screenshots/AS-002-E02-cross-owner-404.png) | AS-002: Avery denied access to Morgan order, HTTP 404 | Screenshot excerpt, credentials not included in extracted image |
| [AS-003-E01-ops-queue-200.png](screenshots/AS-003-E01-ops-queue-200.png) | AS-003: Operations can access admin queue, HTTP 200 | Screenshot excerpt, credentials not included in extracted image |
| [AS-003-E02-customer-admin-get-403.png](screenshots/AS-003-E02-customer-admin-get-403.png) | AS-003: Customer denied admin queue, HTTP 403 | Screenshot excerpt, credentials not included in extracted image |
| [AS-003-E03-customer-ship-post-403.png](screenshots/AS-003-E03-customer-ship-post-403.png) | AS-003: Customer denied shipping action, HTTP 403 | Screenshot excerpt, credentials not included in extracted image |
| [AS-004-E01-profile-tamper-303.png](screenshots/AS-004-E01-profile-tamper-303.png) | AS-004: Profile submission with extra fields returned HTTP 303 | The request body is outside the excerpt. Extra fields are analyst-reported. |
| [AS-005-E02-old-session-replay-401.png](screenshots/AS-005-E02-old-session-replay-401.png) | AS-005: Supporting crop lacks a visible replay status line | Screenshot excerpt, credentials not included in extracted image |
| [AS-006-E01-valid-csrf-303.png](screenshots/AS-006-E01-valid-csrf-303.png) | AS-006: Supplied valid-control label; visible POST response is 400 | Screenshot excerpt, credentials not included in extracted image |
| [AS-006-E03-invalid-csrf-400.png](screenshots/AS-006-E03-invalid-csrf-400.png) | AS-006: Supplied invalid-token label; visible GET response is 401 | Screenshot excerpt, credentials not included in extracted image |
| [AS-004-E02-db-roles-unchanged.png](screenshots/AS-004-E02-db-roles-unchanged.png) | SQLite synthetic users retain customer and admin roles | Snapshot supports role column only, not necessarily every protected field |
| [AS-003-S01-autorize-summary.png](screenshots/AS-003-S01-autorize-summary.png) | Autorize Enforced summary for /admin/orders | Do not treat extension label alone as the verified result |
| [AS-008-E04-profile-raw-escaped.png](screenshots/AS-008-E04-profile-raw-escaped.png) | AS-008: Stored profile raw HTML output escaping | Reviewed raw quoted attribute; marker is escaped |
| [AS-008-E01-catalog-raw-escaped.png](screenshots/AS-008-E01-catalog-raw-escaped.png) | AS-008: Reflected search raw HTML output escaping | Reviewed raw quoted attribute; marker is escaped |
| [AS-008-E03-profile-browser-marker.png](screenshots/AS-008-E03-profile-browser-marker.png) | Browser shows stored marker literally in profile field | Browser presentation supports, does not replace, raw HTTP response |
| [SM-001-public-catalog-altered-cookie-200.png](screenshots/SM-001-public-catalog-altered-cookie-200.png) | Public catalog with altered cookie, 200 | Private-route denial is analyst-reported. |
| [AS-010-E02-duplicate-shipment-409.png](screenshots/AS-010-E02-duplicate-shipment-409.png) | Order 2 shipment conflict, 409 | First 303 and final VC-1002 state lack separate captures. |

The [additional evidence guide](additional-evidence.md) preserves the supplied captions. AS-001 anonymous denial, AS-007 search comparisons, AS-011 validation and AS-012 local configuration rely on the analyst’s account. The conflict response includes no-store on that response only.

## Missing evidence

A screenshot is **not** claimed for the exact initial AS-005 authenticated profile and logout pair, the no-cookie comparison, the AS-006 missing-CSRF attempt, the post-denial VC-1002 fresh state check, or the search-field DOM Inspector view. The written analyst observations and the separate automated source tests cover some of those assertions but must not be passed off as image proof.

The original filenames and embedded headings preserve the supplied labels. AS-005-E02 has no legible replay status line. AS-006-E01 shows POST /profile returning 400; AS-006-E03 shows GET /profile returning 401. Neither CSRF image establishes its labeled comparison. The manual dispositions use the analyst’s written observations for these steps. Separate sessions and differing timestamps preclude reconstructing one continuous transaction.

AS-002-E01a was trimmed to remove selected text from the Inspector sidebar. AS-004-E02 was cropped to the synthetic result table. The other 13 original excerpts and both additional screenshots retain their supplied pixels.
