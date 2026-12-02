# Technical security assessment · Checkpoint 2

**Decision.** The analyst's observations support the tested order, role, field, logout and profile-CSRF boundaries. Catalog output encoding passed in the sampled attribute. AS-008-E04 confirms escaping in the stored display-name attribute for the same marker. The six selected comparisons confirmed no exploitable vulnerability. This is an interim assessment of the loopback storefront at `b01e77e`. It covers a subset of the ASVS-based plan.

## Evidence and interpretation

|Question|Control reviewed|What the observation establishes|
|---|---|---|
|Can Avery read Morgan's order?|Owner and order ID are bound in the detail lookup.|Morgan's 200 establishes existence. Avery's 404 for the same object and absence of Morgan's content support the owner boundary.|
|Can Morgan ship an order or assign protected fields?|Server-side role policy, fixed UPDATE columns and session-derived identity.|A recognized customer received 403 on both admin operations, and the order remained processing. The profile redirect alone established little; unchanged role, email, ownership and subsequent access restrictions support field enforcement.|
|Does logout revoke the old identity? Does the form require its token?|Backend session deletion and session-bound CSRF validation.|The previously authorized profile request received 401 on replay. The profile stayed unchanged after missing and invalid CSRF tokens. The manual evidence covers this form and logout sequence.|
|Does the inert marker stay inside its HTML attribute?|Jinja escaping in quoted catalog and profile attributes.|Raw catalog HTML and the decoded DOM agree. E04 shows encoded delimiters in the raw profile input. E03 shows its literal rendered value.|

The manual record identifies actors, statuses, state changes, missing values and supplementary artifacts. Fifteen sanitized excerpts supplement the written observations. Three caption discrepancies qualify the HTTP evidence. [Screenshot review](../evidence/manual/README.md) Six other planned cases remain manually NOT TESTED. The historical automated baseline independently returned 38 passed in 2.69s (quiet run) and 38 passed in 2.77s (verbose run) on macOS arm64, Python 3.12.14. Those results do not set a manual disposition. [Manual evidence](../evidence/manual/analyst-observations.md) · [Automated evidence](../evidence/automated/baseline.txt) · [Case and requirement mapping](../docs/assessment/asvs-traceability.csv)

## Findings and residual risk

An **observed defensive control** met the defined expectation in a specific comparison. An **untested requirement** lacks a qualifying observation. An **inconclusive** subcheck has some evidence but lacks a decisive artifact. A **confirmed vulnerability** requires evidence of a violated security requirement and resulting impact. The confirmed-findings register contains zero entries. [Findings register](../findings/findings-register.csv)

|Source or scope limitation|Consequence|Recommendation|
|---|---|---|
|Fulfillment retains the resulting status without an operator or transition time in the order record.|The order alone cannot resolve who shipped it or when. This source observation does not demonstrate unauthorized shipment.|If attribution becomes a business requirement, record actor, order and time atomically with the successful transition. Test that rejected and duplicate requests cannot create successful-transition records.|
|Password-only authentication; MFA requirement remains open.|A valid password is sufficient to authenticate within this model.|Prioritize MFA for operators before a broader deployment. At implementation, cover incomplete factor flows and privileged access in regression tests.|
|Local HTTP, single-process throttling and a file database.|This run supplies no production TLS, trusted-host, proxy, multi-worker throttling or runtime assurance.|Review the actual deployment architecture before exposure. Verify secure cookies over real HTTPS, proxy trust, host restrictions and runtime configuration there.|
|Incomplete visual evidence for session and CSRF comparisons.|The reported outcomes cannot all be reconstructed from the supplied images.|Retain the original observations; seek corrected sanitized status-line excerpts for independent verification.|

No application fix or closed remediation is supported by this checkpoint. Retain the existing ownership, role, session and CSRF regressions. The complete regression suite at f1d3d8f passed all 42 cases in 3.00s. New checks cover both sides of the idle deadline, stored-profile encoding and sampled catalog error bodies. [Full regression transcript](../evidence/automated/milestone-3.txt) [Source review](../docs/assessment/secure-code-review.md)
