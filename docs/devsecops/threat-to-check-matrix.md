# Milestone 3 threats and CI checks

The assessment identifiers refer to the [ASVS traceability register](../assessment/asvs-traceability.csv) and [STRIDE model](../assessment/threat-model.md). Every named pytest function runs through the normal application boundary in the [regression job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059114). The manual evidence stays tied to the Milestone 3 revision.

| Threat and affected business operation | CI evidence | What remains outside the check |
|---|---|---|
| AS-001/002. An anonymous or peer customer reads purchase history | `test_logged_out_access`, `test_invalid_cookie_public_and_private_access`, `test_customer_boundary` | Synthetic orders and identities only |
| AS-003/004. A customer ships an order or changes protected account fields | `test_live_role_demotion`, `test_customer_boundary`, `test_admin_scope_and_transition` | Operator MFA and audit attribution |
| AS-005/006. Revoked or expired sessions and invalid form tokens authorize writes | `test_session_rotation_and_revocation`, `test_idle_timeout_boundary`, `test_expiration`, `test_csrf_for_all_writes` | Browser and deployment-specific session behavior |
| AS-007/008. Search changes record selection or rendered data creates markup | `test_search`, `test_html_contexts`, `test_stored_profile_attribute_encoding`. CodeQL checks modeled code flows. ZAP inspects public HTTP responses. | Exact SQL and HTML contexts exercised. ZAP has no authenticated profile coverage. |
| AS-009. Repeated login work or guest session creation exhausts capacity | `test_login_attempt_budget`, `test_anonymous_allocation_budget` | Automated-only in Milestone 3. No load or distributed rate-limit test. |
| AS-010. Duplicate shipping changes fulfillment twice | `test_admin_scope_and_transition` and `test_two_concurrent_ship_requests` inspect response and resulting state | Local SQLite concurrency. The recorded manual VC-1002 observation is separate. |
| AS-011/012. Errors disclose diagnostics or response settings expose private data | `test_unsupported_order_identifiers`, `test_catalog_error_responses`, `test_https_cookie_configuration`, session tests and passive public response checks | Production TLS, proxy trust, trusted hosts and runtime settings |
| A dependency change brings a known vulnerability into the test runner or application | Resolved inventory audit plus PR dependency diff | Unknown advisories, malicious packages without advisories and OS packages |
| A PR gains excessive CI privileges or publishes sensitive HTTP evidence | Job-scoped permissions, immutable actions, isolated scan and explicit artifact allowlists | Workflow changes can weaken checks. Maintainers must inspect workflow, action and policy diffs. |
