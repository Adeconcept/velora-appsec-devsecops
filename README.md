# Velora Secure Commerce

I used a synthetic Flask storefront to investigate two questions with business consequences. Could one customer read another customer's purchases? If an order was marked shipped, could Operations establish which account made the change and when?

I defined the security requirements and acceptance criteria, compared customer and administrator behavior in Burp Suite, and checked browser responses and persisted state in Kali. I used Codex to help implement the Flask controls, regression tests and CI workflow and to prepare the documentation. The reports identify what I observed directly, what has a retained capture and what GitHub Actions verified.

## Results and decisions

| Workstream | Decision and measured result | Evidence |
|---|---|---|
| Application security assessment | I tested 11 of 12 planned cases manually. Morgan could read her order (200). Avery received 404 for the same order, without Morgan's private content. Login abuse controls had automated coverage only. | [Assessment case study](portfolio/web-application-security-assessment.md) · [Manual evidence register](evidence/manual/README.md) |
| DevSecOps security automation | Five GitHub Actions jobs gate up-to-date PRs to `main`. The rollout identified a vulnerable pytest pin and an audit that omitted one dependency. The corrected audit verified all 12 exact pins. | [CI case study](portfolio/devsecops-security-automation.md) · [Verified audit](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059347) |
| Browser response hardening | A policy tailored to the storefront’s stylesheet and forms brought missing CSP, framing and nosniff alerts from 3, 2 and 4 instances to zero each across the same four public GETs. | [Browser case study](portfolio/browser-security-hardening.md) · [Before](evidence/automated/milestone-4/zap-summary.json) · [After](evidence/automated/milestone-5/zap-summary.json) |
| Fulfillment auditability | I verified that an authorized shipment returned 303 and that SQLite recorded the acting account, transition and UTC time. The merged fulfillment PR passed all five checks and **56 automated tests**. | [Fulfillment case study](portfolio/fulfillment-auditability.md) · [SQLite capture](evidence/manual/milestone-6/M6-06-sqlite-actor-attribution.webp) · [Final fulfillment CI](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47188287688) |

This is a self-directed local project with synthetic accounts and orders. No exploitable vulnerability was confirmed in the scoped manual assessment. The passive scan covers public responses. Private workflows have separate manual and regression evidence. Production transport, proxy configuration and administrator MFA remain outside the verified controls.

[Recruiter overview](portfolio/RECRUITER_OVERVIEW.md) · [Interview guide](portfolio/INTERVIEW_PREP.md) · [Threat model](docs/assessment/threat-model.md) · [Selected ASVS mapping](docs/assessment/asvs-traceability.csv) · [Authorization matrix](docs/access-control.md)

## Run the storefront locally

From the repository root, use Python 3.12. If it is outside your PATH, use the interpreter’s full path in the first command.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m flask --app velora init-db
python -m flask --app velora seed-demo
python -m flask --app velora seed-accounts
python -m pytest -q
VELORA_HTTPS=0 python -m flask --app velora run --no-debug --no-reload --host 127.0.0.1 --port 5050
```

The account seed prompts for three separate synthetic passwords of 15–128 characters. Keep them private. Initialization and seeding can be repeated. Existing password hashes, profile edits and shipment states are preserved. The local database lives under the Git-ignored `instance/` directory, and tests use temporary databases. Back up an existing database before upgrading. [Schema upgrade and verification](reports/milestone-6-fulfillment-auditability.md#upgrade-and-verification)

Open the local catalog and search for **notebook**. In a fresh seed, Avery (`avery@example.test`) owns VC-1001 and Morgan (`morgan@example.test`) owns VC-1002. Sign in as `ops@example.test` to open **Manage fulfillment** and inspect the history for either order. To see the transaction on disposable data, ship one processing order and reopen its history. Stop the loopback server with Ctrl-C. [Local catalog](http://127.0.0.1:5050/) · [Application architecture](docs/architecture.md)
