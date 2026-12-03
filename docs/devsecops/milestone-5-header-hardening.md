# Milestone 5 proposal · Browser response protections

Start a separate feature branch from updated `main` after PR #3 merges. The intended change is a response-header policy for the local storefront. Implementation, browser observations and post-change measurements belong in that PR.

## Evidence and risk

The reference is ZAP 2.17.1 in run 46985521399 at PR head `82cadf2adef1bcb1fa479d8725c76fe61540ac3d`. All four public GETs returned the expected 200. The counts below are scanner instances for those requests. Private routes need separate application-level verification. [ZAP job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059719) · [Retained summary](../../evidence/automated/milestone-4/zap-summary.json)

| Rule | Before | Impact and proposed disposition |
|---|---:|---|
| 10038 · Missing CSP | 3 | A browser has fewer restrictions on resources it can load if unintended markup reaches a page. Enforce a policy derived from Velora's templates. |
| 10020 · Missing framing protection | 2 | An unrelated site could frame an unprotected page and mislead a user about what they are clicking. Deny framing throughout the app, including fulfillment. The scan sampled only public routes. |
| 10021 · Missing content type options | 4 | Type confusion can make a browser accept a resource in an unintended context. Send nosniff and verify HTML and stylesheet media types. |
| 10036 · Server version disclosure | 4 | The CI development server identifies its software. Assess this at the actual serving layer when one exists. |
| 10031 · User-controllable attribute | 1 | The catalog reflects search text into a quoted, escaped input value. Retain the informational classification and escaping regression. A change in classification requires reproducible evidence. |

## Policy and placement

The base template loads one same-origin stylesheet. Its CSS uses local fonts and references no external files. The templates use same-origin navigation and forms. Inspection found no scripts, inline styles, remote assets or embedding requirement. The account blueprint adds private cache and session headers. Public catalog, static and unmatched routes can bypass that blueprint. [Templates](../../velora/templates) · [CSS](../../velora/static/catalog.css) · [Account response hook](../../velora/access.py) · [App factory](../../velora/__init__.py)

Add an application-wide `after_request` hook in the factory. Set each policy header once. Preserve existing status, redirects, cookie issuance and deletion, private cache directives and Flask's response-specific media types.

| Proposed header | Value |
|---|---|
| Content-Security-Policy | `default-src 'none'; style-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'` |
| X-Frame-Options | `DENY` |
| X-Content-Type-Options | `nosniff` |

The default denies script and unused resource types. The stylesheet is the one required fetch exception. Same-origin forms support search, login and authorized writes. Explicit base and framing directives cover policies outside the default fetch directive. DENY provides compatible framing protection for clients that recognize the older header. SAMEORIGIN would permit an embedding use case Velora does not have. A report-only CSP could help inventory a larger site, but this small resource set can be exercised directly with enforcement enabled. Keep contextual escaping, CSRF and server-side authorization in place.

## Implementation and review evidence

1. Exercise the app through its normal Flask test client. Add focused header assertions for public catalog, search, product, CSS, login, signed-in profile and fulfillment. Include a successful form redirect and representative errors, including anonymous 401, denied customer 403, unmatched 404 and rejected CSRF 400. Assert one effective value per header, HTML served as `text/html` and the stylesheet as `text/css`. Keep private pages' no-store behavior and the static resource's own cache semantics.
2. Run the existing suite plus the new tests. Preserve checks for escaped search output, login/logout, CSRF acceptance and denial, order ownership and the successful and duplicate shipment transitions. In a local browser with synthetic accounts, verify that CSS actually loads and that search, sign-in, profile editing and fulfillment work under the enforced CSP. Record any browser policy violations. Header presence in pytest alone cannot establish browser compatibility.
3. Run the same pinned isolated catalog harness with its existing ZAP digest, plan, seed, passive rules and four GETs to `/`, `/?q=notebook`, `/products/1` and `/static/catalog.css`. Check the expected statuses and scan completion before interpreting alert counts. Keep the complete sanitized summary and any new rule IDs. An absent rule counts as zero observed only after confirming equivalent scan coverage. [Harness](../../.github/ci/passive-catalog.sh) · [Request plan](../../.github/ci/catalog-plan.yaml)
4. In the new PR's before-and-after report, cite both commit SHAs, run and job links, scanner version, actual pytest outcome, relevant code and browser observations. Extend the five baseline rows with measured counts, new alerts and a disposition for each difference. Explain residual exposure and any coverage change. Only propose a narrow gate for the three implemented protections once repeat runs demonstrate reliable detection. Leave scanner rules and scope intact.
5. Seek technical review of the code, compatibility evidence and remaining risk. Production headers, proxies and TLS need evidence from a real serving layer. Snyk, authenticated active DAST, administrator MFA and fulfillment audit attribution remain separate initiatives.
