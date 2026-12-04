# Velora Secure Commerce · Recruiter overview

I’m a Security+ certified product designer with over six years of product design experience, focused on application and product security. Velora is my self-directed engineering portfolio. I used a local commerce application with synthetic customers and an Operations role to examine how access decisions affect purchase privacy and fulfillment integrity.

**My contribution.** I scoped the security questions, set the acceptance criteria and ran the manual HTTP, browser and SQLite checks in Kali. Codex assisted with implementation, test code, CI configuration and documentation. GitHub Actions produced the automated results linked below.

| Question for review | Evidence |
|---|---|
| Can I distinguish an authorization decision from a missing resource? | I verified that Morgan could read her order before testing Avery against the same order. [Assessment comparison](web-application-security-assessment.md) |
| Can I turn a finding into a reviewable control? | The CI rollout found a vulnerable test dependency and an incomplete audit. The gate now checks the full pinned inventory. [DevSecOps case study](devsecops-security-automation.md) |
| Can I measure remediation and explain what remains? | Three browser-header alerts fell to zero in the comparable passive scan. I also recorded the blocked favicon and the functioning stylesheet and forms in Firefox. [Browser case study](browser-security-hardening.md) |
| Can I verify a security property beyond an HTTP status? | I matched the authorized shipment redirect to a persisted event with the operator ID and UTC time. Automated tests separately exercised rollback and concurrent requests. [Fulfillment case study](fulfillment-auditability.md) |

The final fulfillment PR passed all five required jobs and 56 tests. Production deployment, authenticated active DAST and cloud IAM assurance are outside this project's evidence. [Hosted results](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47188287688) · [Project and local setup](../README.md)
