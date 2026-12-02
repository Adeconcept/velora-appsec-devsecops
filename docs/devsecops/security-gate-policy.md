# Merge policy for main

The repository maintainer owns the merge decision. Inspect the checks on the latest PR head. A skipped, cancelled, stale or missing required PR check does not satisfy this policy.

| Check | Job behavior | Merge decision |
|---|---|---|
| Security regressions | Required, enforcing in CI. A broken install, missing dependency or failed assertion returns a failing job. | Stop. Identify the changed control or fixture. Require a reviewed correction and a passing run. |
| Python dependency audit | Required, enforcing in CI. Fails on known advisories, collection errors or an inventory mismatch. | Stop for triage. A new actionable high or critical issue requires remediation before merge. Lower-severity issues also fail under the current no-exceptions configuration. |
| PR dependency review | Required on PRs. Fails on new high or critical vulnerable dependencies. Runs against the repository dependency graph. | Check the added package, version, advisory, scope and reachability. Existing vulnerable pins also fall under the full inventory audit. |
| Python CodeQL | Required successful analysis and upload. The separate GitHub Code Scanning result reports alerts in changed code. | An analysis failure stops review. AppSec reviews new alerts for affected flows, preconditions and impact. Hold the PR for actionable high or critical findings. Automatic blocking on alert severity needs an additional repository rule. |
| Passive catalog scan | Required successful execution, HTTP expectations and report generation. Individual alerts are advisory and reported. | Investigate new high/medium alerts before approval. Record evidence, affected response, exposure and owner. Promote a rule to an enforced threshold after confirming repeatability and defining its acceptable baseline. Info alerts alone do not fail a job. |
| Snyk | Conditional, no credentialed integration. | Outside the required check set. |
| Deployment-specific and authenticated DAST | Planned for separate review. | CI supplies no production TLS, proxy, browser or private-session scan assurance. |

## GitHub enforcement status

**Job failure propagation is implemented. Branch-level enforcement is incomplete.** The current repository had no active ruleset. An import targeting only `refs/heads/main` reached the owner reauthentication step before GitHub could save it. Until activation, review the required checks manually and hold any PR with a missing or failed result.

To activate the prepared policy, open **Settings → Rulesets → New ruleset → Import a ruleset** and select [main-checks.json](main-checks.json). Review **Active**, target **main**, empty bypass list, **Require a pull request before merging**, and **Require status checks to pass** with the branch up to date. Require these five contexts from GitHub Actions: `Security regressions`, `Python dependency audit`, `PR dependency review`, `Python CodeQL`, `Passive catalog scan`. Choose **Create** and complete GitHub’s owner verification. Confirm the saved ruleset and its required checks in the PR merge box. No minimum reviewer count is encoded for this solo portfolio. [Repository rulesets](https://github.com/Adeconcept/velora-appsec-devsecops/settings/rules)

## Triage and exceptions

1. The change author records the affected version, route or source location, rule or advisory ID, run link, impact and proposed fix. AppSec reviews reachability and the relevant threat or ASVS case.
2. A false positive needs a specific explanation and corroborating source, test or response. Preserve the scanner output and classification. A noisy result without evidence remains open.
3. For an accepted risk, record the owner, justification, affected scope, compensating control, approval, expiry date and retest condition in the PR or a linked issue. The repository maintainer approves within the local assessment scope. Production exposure needs a new review. Unresolved actionable high or critical findings block approval.
4. Any automated exception requires a separate reviewed change limited to the exact rule, package and version or route. Evidence of equivalent protection and an expiry check must accompany it. No exceptions or ignores are configured. Changing scope or extending expiry requires fresh approval. Tool outages and missing artifacts are failed verification, never evidence of a clean scan.
