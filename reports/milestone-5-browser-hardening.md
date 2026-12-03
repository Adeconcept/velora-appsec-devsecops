# Browser security hardening · Velora Secure Commerce

Velora’s catalog needs one stylesheet. Customers and fulfillment staff need ordinary forms. None of those flows requires scripts, external assets or embedding the storefront in another page. Milestone 4 found that the browser received no explicit policy for these boundaries. An unrelated site framing a fulfillment page could mislead an operator about a click. An overly permissive resource policy would give unintended markup more opportunity to load content. The assessment established missing defenses without demonstrating either an unauthorized shipment or script execution. [Reference assessment](milestone-4-security-automation.md) · [Design specification](../docs/devsecops/milestone-5-header-hardening.md)

## Engineering decision

The Flask factory sets these headers in one application-wide response hook. That placement covers the public catalog, account blueprints, redirects, Flask-served static files and routing errors. The existing account hook still controls private caching and session cookies. [Implementation](../velora/__init__.py) · [Account response handling](../velora/access.py)

| Header | Policy and reason |
|---|---|
| Content-Security-Policy | `default-src 'none'; style-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`. Deny unused fetch types, allow local CSS and same-origin form destinations, forbid base-URL overrides and deny embedding. |
| X-Frame-Options | `DENY` expresses the same framing decision for clients that recognize this header. SAMEORIGIN would permit an embedding use case the storefront does not have. |
| X-Content-Type-Options | `nosniff` tells the browser to honor the declared media type where sniffing would otherwise apply. Flask continues to serve pages as HTML and the stylesheet as CSS. |

A report-only CSP would collect observations without enforcing the restrictions. The narrow resource inventory supports direct enforcement and a focused browser compatibility check. Jinja escaping still protects the reflected search value, and server-side authorization and CSRF checks still govern state changes. [Templates](../velora/templates) · [Stylesheet](../velora/static/catalog.css)

## Automated verification

Nine new pytest cases first failed against the merged Milestone 4 factory because the CSP header was absent. With the hook installed, a fresh local environment using Python 3.12.14 and the pinned pytest 9.0.3 passed `python -m pip check` and returned **52 passed in 3.43s** from `python -m pytest -q`. This includes the original 43 tests. The new cases check one value per header on the catalog, search, product, login, stylesheet, customer profile, fulfillment queue, form redirects and 400/401/403/404/409 responses. They also check media types and private versus static cache behavior. Existing cases verify cookie rotation, CSRF, ownership and shipment persistence. [Regression tests](../tests/test_accounts.py)

The reference run tested PR head `82cadf2adef1bcb1fa479d8725c76fe61540ac3d`. The implementation run tested PR head `0d1e23dd96770801b6c5e2a6352a7bad1877726c`. Both ran the same ZAP 2.17.1 image digest, isolated catalog harness, four GETs, expected 200 statuses and passive rules. The implementation log shows the requestor visiting the catalog, notebook search, product 1 and CSS, followed by completion of the passive queue and report. All five required jobs passed. Hosted pytest recorded **52 passed in 4.07s**. [Reference job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059719) · [Implementation run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47130654803) · [Hosted pytest](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47130654803/job/144339096902) · [Repeat scan](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47130654803/job/144339096855)

| ZAP rule | Before | After | Interpretation |
|---|---:|---:|---|
| 10038 · Missing CSP | 3 | 0 | All sampled HTML responses received the enforced policy. |
| 10020 · Missing framing protection | 2 | 0 | The framing alert disappeared from the same public sample. |
| 10021 · Missing nosniff | 4 | 0 | All four sampled responses supplied nosniff. |
| 10036 · Server version disclosure | 4 | 4 | The CI Flask development server still adds a version-bearing Server header. Assess the serving layer chosen for any future deployment. |
| 10031 · User-controllable HTML attribute | 1 | 1 | Search still reflects text in a quoted input value. The escaping tests and prior raw HTML inspection support the informational disposition. |

The repeat report contained only the last two rule IDs. Zero means the rule was absent from the completed report for this sample. The targeted pytest assertions now fail a PR if an expected header changes. No scan rules or routes were altered. [Before JSON](../evidence/automated/milestone-4/zap-summary.json) · [After JSON](../evidence/automated/milestone-5/zap-summary.json) · [Catalog escaping tests](../tests/test_catalog.py) · [Prior manual encoding evidence](manual-security-validation.md)

The CI run on the revision used for the Firefox assessment also passed all five required jobs. Pytest recorded **52 passed in 6.52s**, and the passive scan again reported four server-version instances and one reflected attribute. [CI on the analyst-tested revision](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47131085365)

## Kali Firefox manual results

**The analyst reported PASS for all nine cases on the local storefront.** The tested Firefox workflows remained functional under the new CSP on Kali Linux at commit `9c4daba8c544aed05596ab40687ebc562ebd657a`. The table records the analyst’s written results. The exact Firefox version is pending. [Tested revision](https://github.com/Adeconcept/velora-appsec-devsecops/commit/9c4daba8c544aed05596ab40687ebc562ebd657a)

| ID | Browser workflow | Analyst result |
|---|---|---|
| F01 | Catalog styling | PASS |
| F02 | Search and product details | PASS |
| F03 | Customer authentication | PASS |
| F04 | Profile modification | PASS |
| F05 | Customer order access | PASS |
| F06 | Administrator fulfillment | PASS |
| F07 | Order-state persistence | PASS |
| F08 | Expired or absent session | PASS |
| F09 | Browser policy compatibility | PASS |

**Evidence limits.** The analyst supplied case outcomes only. Screenshots, sanitized response headers and per-request HTTP statuses are pending for F01–F09. No capture is available to match to a test ID. F08 groups expired or absent sessions and the submission does not identify which condition was exercised. F09 establishes the reported functional result. Console warning details and deviations were unspecified. The HTTP statuses in the automated verification section come from pytest and the passive scan.

**Review scope.** The manual results support the tested workflows in this Kali Firefox environment. The scan comparison covers four public GETs. Private-route and error-response header assertions come from pytest. The development server’s version disclosure and informational search reflection remain recorded above. Production transport, proxy behavior and other browsers remain outside this assessment.

### Reproducing the Firefox check

Use a fresh checkout and its disposable synthetic database so the shipment check leaves your earlier evidence database intact. In Kali, with a Python interpreter that supports the pinned requirements, run the following in a terminal.

```sh
review_dir=$(mktemp -d)
git clone --branch feature/milestone-5-header-hardening --single-branch https://github.com/Adeconcept/velora-appsec-devsecops.git "$review_dir/velora"
cd "$review_dir/velora"
git switch --detach 9c4daba8c544aed05596ab40687ebc562ebd657a
git rev-parse HEAD
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m flask --app velora init-db
python -m flask --app velora seed-demo
python -m flask --app velora seed-accounts
python -m flask --app velora run --host 127.0.0.1 --port 5051
```

Choose fresh synthetic passwords at the hidden prompts. In Firefox, open Developer Tools, enable persistent logs in Network and Console and disable the network cache while the toolbox is open.

1. Visit `http://127.0.0.1:5051/` and reload. Check the document for the three policy values above. Inspect `/static/catalog.css` for HTTP 200 and `text/css`. In Inspector, confirm a visible catalog style comes from that file.
2. Search for **notebook** and open **Field Notebook**. Check the result and product page. Inspect Console for blocked resources or form submissions throughout the following steps.
3. Choose **My account**, sign in as `avery@example.test` and save a new synthetic display name. Check that the normal login and save POSTs each redirect with 303 and that reloading the profile retains the edit. Open **My orders**, inspect VC-1001 and sign out.
4. Sign in as `ops@example.test`, open **Manage fulfillment** and mark VC-1001 shipped in this disposable database. Check for the 303 and the updated queue. Sign out, sign back in as Avery and confirm the order detail shows **shipped**.
5. Sign out and open `/profile` directly. Check for 401 and the three policy headers. Record the commit SHA, Firefox version, observed statuses, CSS and form behavior and any CSP or MIME console messages. Share only sanitized excerpts, omitting cookies, passwords, form tokens and request bodies. Stop the local server with Ctrl-C.
