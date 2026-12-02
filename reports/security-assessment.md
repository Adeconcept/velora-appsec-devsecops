# Technical security assessment · Milestone 3 final review

**Decision.** Recommend approval of the local assessment for merge. Eleven of twelve planned cases were exercised manually on the loopback storefront at `b01e77e`. No exploitable vulnerability was confirmed in these comparisons. AS-009 remains automated-only. Each decision applies to the reported inputs, identity and environment.

## Evidence and interpretation

|Question|Control reviewed|What the observation establishes|
|---|---|---|
|Can Avery read Morgan's order?|Owner and order ID are bound in the detail lookup.|Morgan's 200 establishes existence. Avery's 404 for the same object and absence of Morgan's content support the owner boundary.|
|Can Morgan ship an order or assign protected fields?|Server-side role policy, fixed UPDATE columns and session-derived identity.|A recognized customer received 403 on both admin operations, and the order remained processing. The profile redirect alone established little; unchanged role, email, ownership and subsequent access restrictions support field enforcement.|
|Does logout revoke the old identity? Does the form require its token?|Backend session deletion and session-bound CSRF validation.|The previously authorized profile request received 401 on replay. The profile stayed unchanged after missing and invalid CSRF tokens. The manual evidence covers this form and logout sequence.|
|Does the inert marker stay inside its HTML attribute?|Jinja escaping in quoted catalog and profile attributes.|Raw catalog HTML and the decoded DOM agree. E04 shows encoded delimiters in the raw profile input. E03 shows its literal rendered value.|

## Catalog, session and fulfillment decisions

- **AS-001 and SM-001.** The analyst reports anonymous private requests were denied. The SM-001 capture shows an altered cookie and an ordinary Pocket Ruler query returning public catalog HTML. The catalog belongs to a public Flask blueprint. On the account blueprint, the server hashes the supplied cookie, binds the digest to a session lookup and checks expiry and the current role. An unmatched cookie yields a guest identity and a 401 for a private route. The analyst reported this private denial. A separate regression presents one invalid cookie to both routes. [Catalog](../velora/catalog.py) · [Session lookup and access policy](../velora/access.py)
- **AS-007 and AS-011.** The analyst reports 200 for SQL-like search terms without unexpected product disclosure or SQL errors. The query binds `q` as the value passed to `instr(lower(name), lower(?))`. It searches for literal text, including percent signs. Invalid identifiers and excessive search input produced expected error responses without observed sensitive diagnostics. Neither case has standalone HTTP captures. SM-001 exercises a different input.
- **AS-010.** The first authorized shipment returned 303 per the analyst. The repeat POST for order 2 returned 409 in AS-010-E02. The database update requires the current state to be processing. An existing order for which no row changes produces a conflict. This limits duplicate fulfillment state changes. The analyst then read order 2 from SQLite on Kali and observed VC-1002 was shipped. AS-010 passes for duplicate-action protection and persisted state. Only the repeat request has a screenshot. [Manual state check](../evidence/manual/additional-evidence.md#as-010-final-state-check) The automated two-client test independently checks a shipped row on order 1 in a temporary database. [Shipment handler](../velora/accounts.py) · [Regression assertions](../tests/test_accounts.py)
- **AS-012.** The analyst reports the cookie and cache settings matched local expectations. AS-010-E02 shows no-store on one response. The broader header comparison is narrative-only. Production TLS was outside the local assessment.

The [manual record](../evidence/manual/analyst-observations.md) and [17-excerpt index](../evidence/manual/README.md) distinguish visible responses from narrative and identify missing state checks. The [ASVS mapping](../docs/assessment/asvs-traceability.csv) records a manual disposition and a separate automated result for each mapped subcheck.

## Findings and residual risk

An **observed defensive control** met the defined expectation in a specific comparison. An **untested requirement** lacks a qualifying observation. An **inconclusive** subcheck has some evidence but lacks a decisive artifact. A **confirmed vulnerability** requires evidence of a violated security requirement and resulting impact. The confirmed-findings register contains zero entries. [Findings register](../findings/findings-register.csv)

|Source or scope limitation|Consequence|Recommendation|
|---|---|---|
|Fulfillment retains the resulting status without an operator or transition time in the order record.|The order alone cannot resolve who shipped it or when. This source observation does not demonstrate unauthorized shipment.|If attribution becomes a business requirement, record actor, order and time atomically with the successful transition. Test that rejected and duplicate requests cannot create successful-transition records.|
|Password-only authentication; MFA requirement remains open.|A valid password is sufficient to authenticate within this model.|Prioritize MFA for operators before a broader deployment. At implementation, cover incomplete factor flows and privileged access in regression tests.|
|Local HTTP, single-process throttling and a file database.|This run supplies no production TLS, trusted-host, proxy, multi-worker throttling or runtime assurance.|Review the actual deployment architecture before exposure. Verify secure cookies over real HTTPS, proxy trust, host restrictions and runtime configuration there.|
|Incomplete visual evidence for session and CSRF comparisons.|The reported outcomes cannot all be reconstructed from the supplied images.|Accept the historical capture gaps. The index archives three mismatched excerpts separately from the evidence supporting the manual conclusions.|

The complete suite passed **43 tests in 2.98s** at `b8489c4` on macOS arm64 with Python 3.12.14. Exact timeout behavior at 899 and 900 idle seconds is clock-controlled pytest evidence. The analyst did not time the cutoff. [Final transcript](../evidence/automated/final-review.txt)

**Usability follow-up.** An expired session currently produces the generic Werkzeug 401 page. A customer-facing page with a sign-in link could explain how to regain access while retaining HTTP 401 and the private response’s no-store policy. This is an enhancement to the recovery experience. The review identified no security fix necessary for this PR.
