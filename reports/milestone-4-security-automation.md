# Milestone 4 · Security automation review

**Decision.** The pipeline is ready for technical review. Maintainers can use its evidence to decide whether to merge. The active [main ruleset](https://github.com/Adeconcept/velora-appsec-devsecops/rules/28656753) requires a pull request, all five successful checks against an up-to-date base, and blocks force pushes. The application remains a local demonstration. [PR #3](https://github.com/Adeconcept/velora-appsec-devsecops/pull/3) · [Verified PR run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399)

## What changed

Milestone 3 established how customer isolation, session handling and duplicate shipment protection behaved at a particular revision. A later change could invalidate those results. Every PR to `main` now exercises the same tests and checks dependency changes, Python source and public HTTP responses. The tests protect customer purchase confidentiality and fulfillment integrity. The other jobs expose different failure modes, including a vulnerable test dependency that the application tests alone would have missed. The same workflow is configured for pushes to `main`, with dependency review limited to PRs. This evidence is from PR validation. [Threat-to-check matrix](../docs/devsecops/threat-to-check-matrix.md)

## Hosted evidence

GitHub ran the workflow on the PR merge revision for head `82cadf2adef1bcb1fa479d8725c76fe61540ac3d`. All five jobs passed. GitHub artifacts expire after seven days. The cited job logs identify the commands and results. [Run and artifacts](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399)

| Check | Observed outcome | Evidence |
|---|---|---|
| Security regressions | CPython 3.12.16 on Ubuntu. Clean pinned installation, pip check passed, **43 passed in 3.71s**. | [pytest job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059114) |
| Python dependency audit | No known advisories returned. An independent inventory assertion verified all 12 exact manifest entries. | [Audit job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059347) |
| PR dependency review | No new vulnerable dependency at the configured high-or-critical threshold. The action inspected changes to workflow actions and the pytest pin. | [Dependency diff](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059610) |
| Python CodeQL | Analysis and SARIF publication succeeded. GitHub’s separate Code Scanning check reported no new alerts in code changed by the PR. This statement is scoped to the diff. | [Analysis job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059668) · [Code Scanning check record](https://api.github.com/repos/Adeconcept/velora-appsec-devsecops/check-runs/143838398544) |
| Passive catalog scan | ZAP 2.17.1 reached the seeded application. The fixed public GETs satisfied their expected responses. Five rule types were reported. | [ZAP job](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059719) · [Retained sanitized output](../evidence/automated/milestone-4/zap-summary.json) |

The three downloaded artifacts contained only their expected JUnit XML, package inventory JSON and ZAP summary JSON files. The passing test-case records contain names, classes and timings. The ZAP artifact contains rule metadata without captured HTTP traffic. No session token, form token or password was identified in the reviewed evidence.

## Dependency finding and correction

**CVE-2025-71176** affects the previous pytest 8.4.2 pin. The baseline pip-audit inventory contains two feed entries for the same advisory. On Unix, the issue concerns how pytest handles its default temporary directory in the presence of another local user. Velora uses pytest as a test tool. A shared developer or test machine is a relevant exposure, while a disposable hosted job reduces the opportunity for a competing local user. The finding establishes an affected dependency, with no observed compromise of the storefront. The PR pins the listed fixed version, 9.0.3. The audit and full regression job above verified the updated environment. [Baseline inventory](../evidence/automated/milestone-4/baseline-pip-audit.json) · [GitHub advisory](https://github.com/advisories/GHSA-6w46-j5rx-g56g)

## Passive findings and disposition

| ZAP rule | Result in this CI environment | Engineering decision |
|---|---|---|
| 10038 · CSP missing | Medium, three HTML responses. Missing browser defense in depth. | Evaluate a content policy against real templates and static assets before a public release. The observation does not establish script execution. |
| 10020 · Framing protection missing | Medium, two instances. Browser framing policy was absent on the sampled pages. | Specify the framing requirement and test a CSP frame-ancestors policy on customer and operator pages before exposure. No authenticated clickjacking scenario was exercised. |
| 10036 · Server version disclosure | Low, four responses. The local Flask development server supplies a version-bearing header. | Review at the serving layer chosen for deployment. CI cannot establish what a production proxy emits. |
| 10021 · Content type options missing | Low, four responses. The sampled responses lacked the anti-sniffing header. | Evaluate adding nosniff with correct media types and response tests. |
| 10031 · User-controllable attribute | Informational, one instance. Search reflects input into a quoted HTML attribute. | Expected reflection in the tested context. The prior raw encoding comparison and current escaping tests support this classification. No confirmed XSS finding. |

The retained summary comes from the ZAP artifact for run 46985521399. Framing rule 10020 recorded three instances in [the earlier run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985081047) and two in this baseline. The count difference alone establishes no remediation. The [Milestone 5 specification](../docs/devsecops/milestone-5-header-hardening.md) defines the comparison for a future code change. No rule is suppressed. AppSec owns review of the header follow-ups before any public deployment or a change to the affected surfaces. A time-limited waiver would require the approvals in the [merge policy](../docs/devsecops/security-gate-policy.md). [ZAP results](../evidence/automated/milestone-4/zap-summary.json) · [Manual encoding evidence](manual-security-validation.md)

## Pipeline defects identified during rollout

- The first workflow failed YAML parsing before a job started. Moving the binary-only pip command into a YAML block scalar resolved the syntax error. GitHub subsequently executed the five jobs. [Failed workflow](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46984116276) · [First executed PR run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46984322608)
- The first successful audit artifact listed 11 of the 12 pins and omitted `packaging`. A successful exit alone was insufficient. The revised audit explicitly checks every pin and compares names and versions. A separate clean venv installation with `--no-deps` and `pip check` verifies that the pinned inventory supplies the project’s runtime and test dependencies on CI Python 3.12. [Earlier audit](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46984322608/job/143833753876) · [Verified inventory](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059347) · [Inventory assertion](../.github/ci/verify-audit.py)

## Acceptance boundary

A test, dependency audit, dependency review, CodeQL execution or passive scan failure requires a maintainer hold. Scanner alerts require contextual review. GitHub ruleset 28656753 enforces the five required job results on an up-to-date PR. Maintainers still decide whether the evidence and residual risks support merging. Snyk has no credentials, and Dependabot scheduling awaits the configuration on the default branch. The current pipeline provides no production TLS, proxy, multi-worker, MFA or authenticated DAST assurance. [Architecture](../docs/devsecops/pipeline-architecture.md) · [Decisions](../docs/devsecops/security-decisions.md) · [Active gate and exceptions](../docs/devsecops/security-gate-policy.md)
