# Velora interview guide

## How do you know the cross-customer 404 protected a real order?

Morgan opened her own order and received 200. I compared Avery's request for the same order and saw 404 without Morgan's private content. The query checks both the order ID and the owner from the server-side session. The positive control gave the denial meaning. [Manual validation](../reports/manual-security-validation.md) · [Order query](../velora/accounts.py)

## Why did a changed cookie still give you a 200 on catalog search?

The catalog is public. I checked the private boundary separately, where an unrecognized session was denied. A catalog 200 says nothing about whether the cookie authenticated a customer. A regression now checks the public and private behavior with the same client. [Assessment case study](web-application-security-assessment.md) · [Regression tests](../tests/test_accounts.py)

## What did the CI rollout catch that passing pytest missed?

The dependency scanner identified an affected pytest version. A separate inventory review then showed the first successful audit had omitted a pinned package. The workflow now compares the actual audited names and versions with the manifest. Reviewers can check both the audit result and its coverage. [CI implementation and evidence](devsecops-security-automation.md)

## Why do you trust the before-and-after header comparison?

The same pinned scanner visited the same four public resources with the same passive rules. Missing CSP, framing and nosniff went from 3, 2 and 4 instances to zero each. In Firefox I checked whether customers could still use the site. The stylesheet loaded and form submissions redirected. The browser also flagged the blocked favicon, which I recorded. [Comparison and Firefox evidence](browser-security-hardening.md)

## Why put fulfillment history in a separate table?

The event records an action, its actor and its time. A future transition can preserve earlier evidence. The extra write creates a failure mode, so both writes share a transaction. My SQLite check showed a committed event. A separate automated test forced an event insertion error and verified an unchanged processing order and zero events. [Decision and verification](fulfillment-auditability.md)

## What would you need before making a production claim?

I would need evidence from the deployed serving layer for TLS, proxy trust and server headers. The local audit table also relies on controlled database access and a trustworthy clock. The two-client concurrency regression covers a specific SQLite scenario. It does not characterize sustained contention or external shipping systems. [Operational limits](../reports/milestone-6-fulfillment-auditability.md#operational-limits)

## How did you handle a scanner alert and an incomplete capture?

The catalog reflected search text in a quoted attribute. I compared raw HTML with the browser's decoded value before classifying it. For the logout comparison I recorded the observed 401 and the missing status line in the retained replay excerpt. The evidence register lets another reviewer see which part of each conclusion can be independently checked. [Assessment evidence register](../evidence/manual/README.md)

## Which work was yours, and where did Codex help?

I set the requirements, performed manual Burp, Firefox and SQLite comparisons, specified evidence corrections and decided which limitations to retain. Codex helped implement the controls and tests, configure CI, and publish the reports. I can show my manual results beside the source code and the hosted test run. [Manual worksheet](../docs/assessment/milestone-6-manual.md) · [Fulfillment CI](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47188287688)
