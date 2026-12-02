# Velora Secure Commerce | Application Security Validation

**Assessment:** Authorized local Flask storefront security assessment

**Analyst:** Adekola Durodola

**Test period:** 1 to 2 December 2026, Europe/Berlin (analyst-supplied test period; excerpt timestamps refer to individual captures)

**Tested revision:** [`b01e77e`](https://github.com/Adeconcept/velora-appsec-devsecops/commit/b01e77e5e0af69fb2fe58a38cd14dc22ac7e8d5a)

**Environment:** Kali Linux in VMware Fusion, Python 3.14.8, Burp Suite Repeater and Autorize, Firefox Developer Tools, SQLite

**Target:** `http://127.0.0.1:5050`, synthetic customer and admin accounts, local-only

**Method:** Manual HTTP comparison, negative authorization tests, postcondition checking, code review and existing automated-regression corroboration

**Standards:** Selected OWASP ASVS 5.0.0 controls and OWASP WSTG v4.2 methods


## Executive security decision

Eleven of twelve case IDs have a scoped manual PASS. AS-009 has automated coverage only. No exploitable vulnerability was confirmed in the observed comparisons. The analyst tested customer confidentiality, profile and shipment integrity, session handling, input processing and local response configuration. The evidence supports conclusions for this synthetic loopback environment.

Reviewers can follow the request, response and resulting state where each was retained. The register identifies the comparisons supported by analyst observations alone.

## Business risk and scope

Velora models a commerce platform where customers may read only their own purchase details, while operational order fulfillment belongs to an administrator. A failure at these boundaries could expose customer purchase data, allow unauthorized shipment status changes, or facilitate unauthorized account-property changes. CSRF, session-revocation and output-encoding controls protect the integrity and confidentiality of these operations.

**In scope:** `GET /orders/<id>`, `GET /admin/orders`, `POST /admin/orders/<id>/ship`, `GET/POST /profile`, `POST /logout` and `GET /?q=...`. Only synthetic accounts were used: Avery, Morgan and Operations. **Out of scope:** production infrastructure, HTTPS transport, cloud, Stripe, payments, real users, exhaustive fuzzing, and full coverage of all ASVS requirements.

## Methodology and summary

| Case | Risk and verified control | Reported manual result | Decision | ASVS 5.0.0 |
|---|---|---|---|---|
| AS-001 | Anonymous access | Analyst reports private requests denied | **PASS**, reported | 8.2.1, 8.3.1 |
| AS-002 | BOLA/IDOR, session-scoped order ownership | Avery order #1 `200`, Avery accessing Morgan order #2 `404`, Morgan order #2 `200`; no peer order disclosed | **PASS**, tested identities | 8.2.2, 8.3.1 |
| AS-003 | Admin privilege boundary and fulfillment state | Operations queue `200`, Morgan queue `403`, Morgan shipment POST `403`, order VC-1002 remained processing | **PASS**, tested operations | 8.2.1, 8.3.1 |
| AS-004 | Mass assignment and protected account properties | Modified profile POST `303`, roles and ownership unchanged, email unchanged per analyst observations | **PASS**, tested fields | 8.2.3 |
| AS-005 | Server-side session termination | Before logout profile `200`, logout `303`, old session replay `401`, no-cookie profile `401` | **PASS**, logout revocation | Selected V7 controls |
| AS-006 | CSRF protection on profile changes | Valid POST `303`, invalid and missing token `400`, unchanged profile | **PASS**, profile form | 3.5.1 |
| AS-007 | Search parameter binding | Analyst reports 200 and expected disclosure boundaries for SQL-like terms | **PASS**, reported | 1.2.4 |
| AS-008 | Contextual HTML output escaping | Catalog raw HTML and stored profile raw HTML escaped marker; browser retained literal text | **PASS**, tested attributes | 1.2.1 |
| AS-009 | Local login admission budgets | No manual run | **NOT TESTED** manually | 6.1.1, 6.3.1 |
| AS-010 | Repeat shipment | Initial 303 reported, repeat 409 captured | **PASS**, response sequence | 2.3.1 |
| AS-011 | Invalid inputs and diagnostic disclosure | Expected errors reported without sensitive diagnostics | **PASS**, reported | 2.2.1, 16.5.1 |
| AS-012 | Local cookie and cache settings | Local inspection matched expectations per analyst | **PASS**, local inspection | 3.3.2, 3.3.4 |

**Evidence qualification:** The screenshots uploaded in this package are *sanitized excerpts*, not original Burp project files. Each was derived from the supplied image. The test narrative also includes observations not independently visible in a single screenshot, for example the database state before a request or a missing-token CSRF attempt. Those are identified below and must not be presented as complete screenshot proof.

### AS-002 | Cross-account IDOR/BOLA

**Threat:** A signed-in customer guesses or modifies an order identifier and receives another customer's order details. **Test:** Compare authorized `/orders/1` for Avery and `/orders/2` for Morgan with Avery's denied request to `/orders/2`.

**Actual:** Authorized owners each received `200`; cross-owner read returned `404`. The response did not contain Morgan's private order content. **Interpretation:** The tested object authorization boundary held. Source review confirms `WHERE id=? AND owner_id=?` in `velora/accounts.py`, using the authenticated identity rather than a user-supplied owner ID. **Business implication:** The tested route prevents an ordinary customer from viewing another customer's purchase information.

![Avery's authorized order](../evidence/manual/screenshots/AS-002-E01a-avery-own-200.png)

*AS-002-E01a. Authorized Avery order read, HTTP 200.*

![Morgan's authorized order](../evidence/manual/screenshots/AS-002-E01b-morgan-own-200.png)

*AS-002-E01b. Authorized Morgan order read, HTTP 200.*

![Cross-owner order denied](../evidence/manual/screenshots/AS-002-E02-cross-owner-404.png)

*AS-002-E02. Cross-owner access request returned HTTP 404. Positive controls establish the target order exists.*

### AS-003 | Function-level authorization

**Threat:** A customer accesses the administrative fulfillment queue or changes another order's shipment state. **Test:** Compare Operations' authorized `GET /admin/orders` with Morgan's denied GET and `POST /admin/orders/2/ship` using a recognized customer session.

**Actual:** Admin GET `200`; customer GET and POST `403`. Morgan's order VC-1002 remained `processing` according to a subsequent application-state observation. VC-1001 was already shipped by an authorized administrator action earlier in the assessment and must not be treated as evidence of unauthorized shipment. **Interpretation:** The tested role boundary was enforced. An earlier `401` with a different cookie was an authentication failure, not proof of a permission check. The Autorize extension's `Enforced` label is supporting evidence only.

![Authorized operations queue](../evidence/manual/screenshots/AS-003-E01-ops-queue-200.png)

*AS-003-E01. Operations role accessed fulfillment, HTTP 200.*

![Customer denied operations queue](../evidence/manual/screenshots/AS-003-E02-customer-admin-get-403.png)

*AS-003-E02. Authenticated customer was denied the admin queue, HTTP 403.*

![Customer denied shipping action](../evidence/manual/screenshots/AS-003-E03-customer-ship-post-403.png)

*AS-003-E03. Customer shipment action rejected, HTTP 403. The exact persisted state is supported by the analyst's fresh-read observation, not by this screenshot alone.*

![Autorize comparison for the queue](../evidence/manual/screenshots/AS-003-S01-autorize-summary.png)

*AS-003-S01. The extension summarizes a comparison. The HTTP responses above provide the status-line evidence.*

### AS-004 | Field-level authorization and mass assignment

**Threat:** User-controlled form fields could change account roles, email or resource ownership. **Test:** Submit Morgan's `POST /profile` with a permitted `display_name` and extra `role`, `email`, `user_id` or `owner_id` parameters, then inspect state.

**Actual:** Modified form returned `303`, role remained `customer`, admin authorization remained denied and the analyst reported email and order ownership unchanged. A SQLite snapshot separately corroborates the user role values. **Interpretation:** The tested protected fields were not modified. The 303 status only confirms a redirect after permitted handling, not that extra fields were applied. Source review shows an explicit `UPDATE users SET display_name=? WHERE id=?` scoped to the current session.

**Caveat:** The ordinary unmodified POST status was originally logged as `Other`, exact value unknown. Do not silently rewrite that historic manual observation. Other ordinary/modified profile updates may have returned `303`, but they are separate captures.

![Modified profile request returned 303](../evidence/manual/screenshots/AS-004-E01-profile-tamper-303.png)

*AS-004-E01. Profile update HTTP 303. The full request body is omitted for credential safety; additional fields are described in the analyst record.*

![SQLite role verification](../evidence/manual/screenshots/AS-004-E02-db-roles-unchanged.png)

*AS-004-E02. SQLite synthetic users retained customer and administrator roles. This image alone does not establish historical before-state of every field.*

### AS-005 | Logout session revocation

**Threat:** Reusing a previously valid session token after logout permits access to private profile data. **Test:** Capture a working authenticated profile request, log out, replay the original request and separately compare an anonymous request.

**Actual:** Morgan GET `/profile` before logout `200`, POST `/logout` `303`, saved-session replay `401`, no profile data exposed, and a fresh no-cookie request `401`. **Interpretation:** The tested session was revoked server-side rather than merely removed from browser storage. The replay-labeled crop lacks a legible HTTP status line. The replay 401 is analyst-reported; separate screenshots of the initial `200`, logout `303` and no-cookie request were not provided in this evidence pack.

![Analyst-labeled replay excerpt without status line](../evidence/manual/screenshots/AS-005-E02-old-session-replay-401.png)

*AS-005-E02. Supplied replay-labeled excerpt. Its visible panels do not independently establish a 401 or the preceding logout.*

### AS-006 | Session-bound CSRF protection

**Threat:** A state-changing request without a valid form token edits a profile. **Test:** Compare a valid profile POST with a request carrying an invalid token and a separate attempt omitting the token.

**Actual:** Valid `303`, invalid `400`, missing `400` (analyst reported), and persisted name unchanged after denial. **Interpretation:** The profile-update endpoint rejected the tested invalid and absent tokens. The response panels in both supplied CSRF files differ from their labels; the missing-token screenshot and postcondition read are not in the attached image set. This test does not claim that every POST endpoint was manually exercised.

![Submitted CSRF excerpt showing POST status 400](../evidence/manual/screenshots/AS-006-E01-valid-csrf-303.png)

*AS-006-E01. File labeled valid 303. The visible POST /profile response shows 400. The request body is omitted; the valid 303 remains analyst-reported.*

![Submitted CSRF excerpt showing GET status 401](../evidence/manual/screenshots/AS-006-E03-invalid-csrf-400.png)

*AS-006-E03. File labeled invalid CSRF 400. It shows GET /profile with 401. The invalid and missing POST comparisons rely on the analyst record.*

### AS-008 | HTML attribute escaping, reflected and stored input

**Threat:** Untrusted HTML input is interpreted as new markup or executable content. **Marker:** `<em>Velora</em> & "Ink"` (inert HTML check, not a proof of comprehensive XSS resistance).

**Catalog:** A raw `GET /?q=...` response showed encoded angle brackets, ampersand and quotes within the `q` input's `value` attribute. **Stored profile:** The supplied raw `GET /profile` screenshot shows `name="display_name" value="&lt;em&gt;Velora&lt;/em&gt; &amp; &#34;Ink&#34;"`; a separate browser screenshot displays the literal marker inside the profile field. **Interpretation:** The previously inconclusive raw stored-profile subcheck now has direct evidence and **PASSes for this sampled context**. Browser Inspector may display decoded quotation marks; this does not contradict escaped raw HTML. Broader XSS payload contexts were not tested.

![Catalog escaped input](../evidence/manual/screenshots/AS-008-E01-catalog-raw-escaped.png)

*AS-008-E01. Reflected search input escaped within the quoted HTML attribute.*

![Profile escaped input](../evidence/manual/screenshots/AS-008-E04-profile-raw-escaped.png)

*AS-008-E04. Raw stored-profile HTML escaped the complete inert marker. Hidden CSRF input was excluded from the excerpt.*

![Browser profile literal marker](../evidence/manual/screenshots/AS-008-E03-profile-browser-marker.png)

*AS-008-E03. Browser displays literal stored profile marker rather than creating a separate `em` element.*

### Additional manual evidence

**AS-010.** The analyst reports that Operations first received 303. The repeat capture shows a 409 for order 2. Neither a saved first response nor a fresh VC-1002 order or database read is available. The [automated fulfillment assertions](../tests/test_accounts.py) verify the resulting status on their own order fixture.

![Order 2 shipping conflict](../evidence/manual/screenshots/AS-010-E02-duplicate-shipment-409.png)

*A repeat shipment request for order 2 returned HTTP 409, consistent with the server's conditional processing-to-shipped state transition. The prior 303 and final state are separately recorded analyst observations.*

**SM-001.** The altered data appeared in the cookie header. The public search term was Pocket Ruler. Protected requests with an invalid session returned 401 per the analyst. A regression now verifies both sides with one invalid cookie. AS-007 concerns separate searches where the analyst varied the query term.

![Public search response with altered cookie](../evidence/manual/screenshots/SM-001-public-catalog-altered-cookie-200.png)

*The public catalog returned HTTP 200 despite an altered session cookie. Unlike protected routes, this endpoint is intentionally available to unauthenticated visitors; the observation is expected and does not demonstrate token theft or injection.*

## Coverage and automated verification

**Original baseline:** Codex recorded 38 passing pytest tests at revision b01e77e on macOS Python 3.12.14 (2.69 seconds quiet run, 2.77 seconds verbose run). The analyst separately reported 38 passing tests with Kali Python 3.14.8; a Kali terminal transcript was not supplied. These are independent from the manual HTTP results.

All twelve cases have scoped passing automated assertions. AS-009 remains the sole case without manual execution. The final regression run at `b8489c4` on macOS arm64 returned **43 passed in 2.98s**. [Assertion mapping](../docs/assessment/asvs-traceability.csv) · [Full transcript](../evidence/automated/final-review.txt)

## Confirmed vulnerabilities and residual risk

**Confirmed exploitable findings in the tested scenarios: zero.** Do not interpret this as a global vulnerability count. A clean findings register is defensible when tests meet the acceptance conditions.

| Residual limitation | Business/security significance | Follow-up |
|---|---|---|
| Fulfillment status lacks persisted operator and transition time | Shipment activity cannot be attributed from the order record alone | Add atomic audit trail before workflows require accountability; regression-test success and rejected actions |
| Password-only authentication | Administrator credentials are a high-value target | Evaluate MFA for operational accounts before broader deployment |
| Local loopback HTTP and in-process throttling | Test setup does not establish production TLS or multi-worker protection | Perform deployment threat review, TLS and cookie tests when hosting is introduced |
| Some manual screenshots are not provided | A second reviewer cannot independently inspect every comparison | Preserve missing raw captures if available; clearly label narrative-only observations |
| Specific session idle-time threshold | User observed reauthentication after inactivity, not exact 15-minute boundary | Automated test admits the request at 899 seconds and rejects it at 900 seconds |

## Reproduction and reviewer navigation

- [Threat model](../docs/assessment/threat-model.md)
- [Attack-surface inventory](../docs/assessment/attack-surface.md)
- [ASVS traceability](../docs/assessment/asvs-traceability.csv)
- [Secure code review](../docs/assessment/secure-code-review.md)
- [Automated baseline transcript](../evidence/automated/baseline.txt)
- [Manual evidence index](../evidence/manual/evidence-index.csv)
- [Existing technical assessment](security-assessment.md)

**Interview summary:** "I tested a local commerce application using Burp Suite with distinct customer and administrator identities. I checked authenticated and denied requests, then verified whether the authorization and profile protections preserved application state. I mapped the evidence to OWASP ASVS, corroborated source-level controls, and documented limitations without inventing vulnerabilities."
