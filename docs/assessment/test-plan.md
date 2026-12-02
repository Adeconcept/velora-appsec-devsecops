# Verification plan · analyst cases

Cases cover selected controls on the merged baseline. Manual dispositions cover eleven cases at the scope stated below. AS-009 has automated coverage only. The named pytest functions have [separate automated evidence](../../evidence/automated/final-review.txt); the ASVS mapping specifies exactly which assertions passed. Use PASS for a verified expectation, FAIL for an evidenced violation, INCONCLUSIVE for insufficient or conflicting evidence, NOT TESTED for pending work, and NOT APPLICABLE when the precondition is outside scope. Record subchecks separately where a case has partial coverage. [Baseline transcript](../../evidence/automated/baseline.txt) · [ASVS mapping](asvs-traceability.csv) · [WSTG v4.2 methods](https://wstg.owasp.org/v4.2/4-Web_Application_Security_Testing/)

## AS-001 · Anonymous access

- **Target and preconditions.** Private routes / guest. Signed-out context.
- **Control and method.** Default-deny role gate. Observe a fresh profile read; consult logged-out method matrix.
- **Expected.** 401 and no account data.
- **Trace.** ASVS 8.2.1 8.3.1. WSTG 4.5 Authorization. Source under `velora/`: access.check_access. Baseline: `test_logged_out_access`.
- **Observed / disposition.** Manual PASS for the reported comparison. Analyst reports anonymous requests to private endpoints were denied. No standalone anonymous-request capture was supplied. [Evidence record](../../evidence/manual/analyst-observations.md)

## AS-002 · Customer ownership

- **Target and preconditions.** GET /orders and detail / customer. Both seeded owners.
- **Control and method.** Session owner in list and detail SQL. Compare legitimate owner views; inspect the paired cross-owner regression.
- **Expected.** Only own rows; regression returns 404 for unrelated and absent rows.
- **Trace.** ASVS 8.2.2 8.3.1. WSTG 4.5 Authorization. Source under `velora/`: accounts.orders, order. Baseline: `test_customer_boundary`.
- **Observed / disposition.** PASS for the scope described here. Avery own order 200, Morgan order 404 without private content; Morgan own order 200. Scope: these detail reads. [Analyst record](../../evidence/manual/analyst-observations.md)

## AS-003 · Admin authorization

- **Target and preconditions.** Admin queue and ship / customer, admin. Separate authenticated contexts.
- **Control and method.** Database role policy. Observe operator queue and customer navigation; inspect direct-denial regression.
- **Expected.** Operator allowed; customer requests denied 403 with order unchanged.
- **Trace.** ASVS 8.2.1 8.3.1. WSTG 4.5 Authorization. Source under `velora/`: access.check_access; accounts.fulfillment, ship. Baseline: `test_admin_scope_and_transition; test_live_role_demotion; test_customer_boundary`.
- **Observed / disposition.** PASS for the scope described here. Operations queue 200; recognized Morgan queue and ship requests 403; VC-1002 remained processing. Different-cookie 401 is separate. [Analyst record](../../evidence/manual/analyst-observations.md)

## AS-004 · Field permissions

- **Target and preconditions.** POST /profile and ship / customer, admin. Record original role, email, order and price.
- **Control and method.** Explicit update columns. Edit own name; compare protected-field assertions before and after.
- **Expected.** Only name or permitted order status changes.
- **Trace.** ASVS 8.2.3. WSTG 4.5 Authorization. Source under `velora/`: accounts.profile, ship. Baseline: `test_customer_boundary; test_admin_scope_and_transition`.
- **Observed / disposition.** PASS for the scope described here. Modified profile POST 303; role, email and ownership unchanged. Ordinary-edit status recorded as Other. Scope: protected profile fields. [Analyst record](../../evidence/manual/analyst-observations.md)

## AS-005 · Session lifecycle

- **Target and preconditions.** Login, profile, logout / customer. Fresh browser session and clock.
- **Control and method.** Password check, token rotation, expiry and revocation. Observe cookie replacement and logout; compare idle and stale-token test assertions.
- **Expected.** Successful login rotates session; invalid credentials fail; stale sessions rejected.
- **Trace.** ASVS 7.2.1 7.2.4 7.3.1 7.3.2 7.4.1. WSTG 4.4 Authentication; 4.6 Session management. Source under `velora/`: access.login, start_session, logout, check_access. Baseline: `test_failed_login; test_session_rotation_and_revocation; test_expiration`.
- **Observed / disposition.** PASS for the scope described here. Logout revocation only: profile 200, logout 303, original read replay 401, no-cookie read 401; no private data. Exact idle interval inconclusive; absolute lifetime and rotation not manually tested. [Analyst record](../../evidence/manual/analyst-observations.md)

## AS-006 · CSRF

- **Target and preconditions.** All account POSTs / permitted role. Valid session and forms.
- **Control and method.** Per-session comparison. Observe ordinary forms; inspect missing and foreign-token regression for all writes.
- **Expected.** Valid forms work; invalid tokens return 400 and leave state unchanged.
- **Trace.** ASVS 3.5.1. WSTG 4.6 Session management. Source under `velora/`: access.check_access; templates/csrf.html. Baseline: `test_csrf_for_all_writes`.
- **Observed / disposition.** PASS for the scope described here. Profile POST only: valid token 303, missing and invalid tokens 400; state unchanged after rejections. [Analyst record](../../evidence/manual/analyst-observations.md)

## AS-007 · SQL parameterization

- **Target and preconditions.** GET / / all. Seeded English catalog.
- **Control and method.** Bound parameters and fixed SQL. Compare notebook, percent sign and an absent name; inspect query construction.
- **Expected.** Notebook matches; literal % and absent name have zero matches.
- **Trace.** ASVS 1.2.4. WSTG 4.7 Input validation. Source under `velora/`: catalog.index; db.connection. Baseline: `test_search`.
- **Observed / disposition.** Manual PASS for the reported comparison. Analyst reports HTTP 200 for SQL-like search terms with no unexpected product disclosure or SQL errors. No raw search comparison was supplied. The catalog query binds q as a literal substring. [Evidence record](../../evidence/manual/analyst-observations.md)

## AS-008 · Contextual escaping

- **Target and preconditions.** GET / and POST/GET /profile / customer. Capture original name.
- **Control and method.** Jinja text and quoted attributes. Use inert punctuation; compare displayed value with encoded HTML.
- **Expected.** Characters remain literal in the same field; no new markup.
- **Trace.** ASVS 1.2.1. WSTG 4.7 Input validation. Source under `velora/`: catalog.index; accounts.profile; templates/catalog.html, profile.html. Baseline: `test_html_contexts; test_customer_boundary`.
- **Observed / disposition.** PASS for the tested catalog and stored-profile attributes. AS-008-E01 and AS-008-E04 show escaped raw values; AS-008-E03 illustrates the stored marker in the browser. [Analyst record](../../evidence/manual/analyst-observations.md)

## AS-009 · Login abuse controls

- **Target and preconditions.** GET/POST /login / guest. Fresh process or known window.
- **Control and method.** Independent admission budgets. Observe one failed sign-in and recovery to valid login; use clock-controlled tests for thresholds.
- **Expected.** Generic failure; budgets enforce 10 checks and 20 allocations per rolling minute, then recover.
- **Trace.** ASVS 6.1.1 6.3.1. WSTG 4.4 Authentication. Source under `velora/`: access.check_access, login; throttle.MinuteBudget.reserve. Baseline: `test_login_attempt_budget; test_anonymous_allocation_budget`.
- **Observed / disposition.** Manual NOT TESTED. Automated PASS for the two local admission budgets and recovery.

## AS-010 · State transition

- **Target and preconditions.** POST /admin/orders/{id}/ship / admin. Processing fixture with owner view.
- **Control and method.** Conditional UPDATE on current status. Observe one shipment and owner view; consult duplicate and concurrent assertions.
- **Expected.** One transition persists; repeat receives 409.
- **Trace.** ASVS 2.3.1. WSTG 4.10 Business logic. Source under `velora/`: accounts.ship. Baseline: `test_admin_scope_and_transition; test_two_concurrent_ship_requests`.
- **Observed / disposition.** Manual PASS for duplicate-action protection and persisted state. The analyst reports a first authorized 303. AS-010-E02 shows the repeat POST for order 2 returned 409. A fresh SQLite query on Kali showed VC-1002 was shipped, as observed by the analyst. Only the 409 has a screenshot. [Evidence record](../../evidence/manual/analyst-observations.md)

## AS-011 · Errors and validation

- **Target and preconditions.** Catalog and order detail / guest, customer. Debug off.
- **Control and method.** Query limits and 404 handling. Compare an absent product and invalid search length; inspect returned body.
- **Expected.** 404 or 400 as applicable; no traceback, query or private data.
- **Trace.** ASVS 2.2.1 16.5.1. WSTG 4.8 Error handling. Source under `velora/`: catalog.detail, index; accounts.OrderIDConverter, order. Baseline: `test_detail; test_search_limit; test_unsupported_order_identifiers`.
- **Observed / disposition.** Manual PASS for the reported comparison. Analyst reports expected errors for invalid identifiers and excessive search input without sensitive diagnostic disclosure. Exact manual statuses and standalone captures were not supplied. [Evidence record](../../evidence/manual/analyst-observations.md)

## AS-012 · Configuration

- **Target and preconditions.** Account headers and public static CSS / all. Loopback HTTP, debug off.
- **Control and method.** Cookie flags and cache policy. Observe headers and actual listener; compare HTTPS-mode header unit test.
- **Expected.** HttpOnly and SameSite=Strict; account response no-store; local Secure exception documented.
- **Trace.** ASVS 3.3.2 3.3.4. WSTG 4.2 Configuration; 4.6 Session management. Source under `velora/`: access.private_headers; __init__.create_app. Baseline: `test_https_cookie_configuration; test_session_rotation_and_revocation`.
- **Observed / disposition.** Manual PASS for the reported comparison. Analyst reports local cookie and cache settings matched expectations. No dedicated header comparison was supplied. Production HTTPS remains untested. [Evidence record](../../evidence/manual/analyst-observations.md)
