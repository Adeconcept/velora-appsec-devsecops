# Velora Secure Commerce

A local Flask storefront for practicing application security engineering. Milestone 2 adds password login, editable profiles, customer-owned order history and an administrator fulfillment queue to the accepted product catalog.

[Authorization matrix and design](docs/access-control.md) · [Catalog architecture](docs/architecture.md) · [Verification record](docs/verification.md) · [Working conventions](AGENTS.md)

## Auditable fulfillment

An authorized shipment commits the status change and one event with the operator account, transition and UTC time. Administrators can inspect history from the fulfillment queue. The case study covers rollback, concurrent requests and upgrading existing orders. [Engineering case study and verification](reports/milestone-6-fulfillment-auditability.md) · [Shipment transaction and history route](velora/accounts.py) · [Security regression tests](tests/test_accounts.py) · [Hosted verification](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47182508658)

## Browser security hardening

Velora applies a restrictive Content Security Policy, denies framing and sets nosniff across storefront responses. The case study compares the same passive catalog scan before and after the change and traces the remaining alerts to their scope. [Milestone 5 case study and browser checklist](reports/milestone-5-browser-hardening.md)

## DevSecOps verification

Pull requests to `main` run the Flask security regressions, audit pinned Python dependencies, review dependency changes, analyze Python with CodeQL and check public catalog responses with passive ZAP rules. The first rollout identified an affected pytest dependency and a gap in audit inventory coverage. Both corrections have hosted evidence. Maintainers use the documented gate to review failures and scanner alerts. The active main-branch ruleset requires an up-to-date PR with all five checks passing and blocks force pushes. The Milestone 4 reference run passed 43 tests in 3.71s, verified 12 dependency pins and reported five ZAP rule types.

[Successful GitHub Actions run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399) · [Technical report and findings](reports/milestone-4-security-automation.md) · [Security gate policy](docs/devsecops/security-gate-policy.md) · [Threat-to-check matrix](docs/devsecops/threat-to-check-matrix.md) · [Milestone 5 hardening plan](docs/devsecops/milestone-5-header-hardening.md)

## Milestone 3 assessment · complete

The analyst exercised 11 of 12 cases on the local storefront. The reported comparisons confirmed no exploitable vulnerability. AS-009 (login abuse controls) has automated coverage only. The evidence index distinguishes 14 supporting screenshots from three excluded excerpts. The final regression suite passed **43 tests in 2.98s** at `b8489c4`.

- [Manual validation with screenshots](reports/manual-security-validation.md) · [Evidence index and missing captures](evidence/manual/README.md)
- [STRIDE model](docs/assessment/threat-model.md) · [Secure code review](docs/assessment/secure-code-review.md) · [ASVS traceability](docs/assessment/asvs-traceability.csv)
- [Session and role enforcement](velora/access.py) · [Order ownership and fulfillment](velora/accounts.py) · [Automated transcript](evidence/automated/final-review.txt)
- [Technical assessment and limitations](reports/security-assessment.md) · [Executive summary](reports/executive-summary.md)

## Run on macOS

Use Python 3.12 with pip. From the repository root, run:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m flask --app velora init-db
python -m flask --app velora seed-demo
python -m flask --app velora seed-accounts
python -m pytest -q
python -m flask --app velora run --host 127.0.0.1 --port 5050
```

If Python 3.12 is installed outside your PATH, substitute the full interpreter path in the first command. Use Control-C to stop the server. Initialization and seeding can be repeated. Your local catalog lives in the Git-ignored instance directory. Tests use temporary databases.

## Review the account flows

On an existing Milestone 1 checkout, run the three Flask setup commands above in order and restart the local server. The schema update adds tables. Product rows and prices are preserved. The account seed prompts for separate local demo passwords (15–128 characters) with hidden input. Use synthetic credentials and keep them in your local password manager. A repeat seed preserves existing password hashes, profile edits and fulfillment status.

1. Select **My account** and sign in as `avery@example.test`. Change the display name and open **My orders**. Order VC-1001 contains two notebooks.
2. Return through **My account**, sign out, and sign in as `morgan@example.test`. Morgan sees VC-1002. The automated suite checks that each customer's detail page is private.
3. Sign in as `ops@example.test`, open **Manage fulfillment**, and mark VC-1001 shipped. Sign back in as Avery to see the updated status.

## Review the catalog

Open [the local catalog](http://127.0.0.1:5050/). Search for **notebook**, open **Field Notebook**, and check the €8.50 price and VL-101 SKU. Follow **Product catalog**, search for **linen**, and use **Show all products** to return to the full list.

Read the index route in `velora/catalog.py` alongside `test_search` and `test_html_contexts` in `tests/test_catalog.py`. The first connects search behavior to SQL parameter binding. The second checks how database values and the query appear in the rendered HTML.

## Repository guide

- `velora/` contains the Flask factory, catalog routes, SQLite connection lifecycle and schema, templates, and CSS.
- `tests/` exercises the application through its Flask HTTP and CLI interfaces.
- `docs/` explains the design, planned roles, evidence and limits.

The repository publishes source and local verification evidence. Run the application on loopback. GitHub-hosted CI provides security verification. Public deployment remains outside this project’s current scope.
