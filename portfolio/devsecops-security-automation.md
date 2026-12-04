# DevSecOps security automation

A green dependency audit initially covered only 11 of the 12 pinned packages. The missing entry was `packaging`. I wanted reviewers to know exactly what had been checked before approving a change. The Codex-assisted pipeline now compares the audited names and versions with the manifest, and a clean install plus `pip check` checks the dependency closure. [Inventory assertion](../.github/ci/verify-audit.py) · [Rollout evidence](../reports/milestone-4-security-automation.md)

## What a pull request must pass

| Required job | Review question |
|---|---|
| Security regressions | Do the allowed and denied flows still work, including ownership, session revocation and duplicate shipment protection? |
| Python dependency audit | Did the advisory check cover every exact project pin and return a successful result? |
| PR dependency review | Does the proposed dependency change introduce a known high or critical vulnerability? |
| Python CodeQL | Did Python source analysis complete and publish its results for review? |
| Passive catalog scan | Did the pinned ZAP scanner reach the four expected public GETs, finish passive analysis and produce its report? |

The rollout found CVE-2025-71176 in pytest 8.4.2, a test dependency. The project moved to 9.0.3. The reference run verified all 12 pins, reported no known advisories and passed 43 tests. It also reported five ZAP rule types, which went to triage. The active main-branch ruleset requires an up-to-date PR with all five checks and blocks force pushes. [Reference run](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399) · [Live ruleset](https://github.com/Adeconcept/velora-appsec-devsecops/rules/28656753)

The passive job runs a seeded catalog in an isolated container network and stores a sanitized alert summary. It exercises no private accounts. I used separate customer and Operations sessions for the manual assessment. Source analysis, dependency advisories and public response inspection each leave different questions for a reviewer. [Workflow](../.github/workflows/security.yml) · [Threat-to-check mapping](../docs/devsecops/threat-to-check-matrix.md) · [Security gate policy](../docs/devsecops/security-gate-policy.md)
