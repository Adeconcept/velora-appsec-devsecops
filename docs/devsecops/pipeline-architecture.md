# Security verification architecture

A pull request to `main` tests GitHub’s proposed merge revision. A push to `main` tests the resulting revision. Independent jobs run on disposable Ubuntu 24.04 GitHub-hosted runners. The concurrency group cancels superseded runs for the same ref. Branch policy and alert triage are described in the [merge policy](security-gate-policy.md). [Workflow](../../.github/workflows/security.yml)

| Job | Inputs and work | Output |
|---|---|---|
| Security regressions | Python 3.12, pinned wheels, `pip check`, full pytest suite. Tests allocate temporary SQLite files and generate synthetic account credentials. | Exit status and JUnit results on success |
| Python dependency audit | Pinned pip-audit in its own job audits every exact project pin against the current advisory feed. An inventory check compares names and versions. The independent clean install uses --no-deps and pip check to detect missing transitive pins. Strict mode fails on collection errors. | Exit status and JSON inventory with advisories |
| PR dependency review | GitHub’s Dependency Review action compares the base and head dependency graphs on PRs. | PR check and dependency diff |
| Python CodeQL | Advanced configuration, Python extraction without a build, default plus security-extended queries. | SARIF uploaded to GitHub Code Scanning and a separate PR alert check |
| Passive catalog scan | ZAP sends fixed GETs to the catalog, search, product detail and stylesheet. Each request expects 200. Passive rules inspect the responses. | Completed scan and JSON summary of rule IDs, names, risks and instance counts |

## Trust boundaries

Treat PR contents, workflow edits and dependencies as untrusted. Checkout credentials are not persisted. Jobs use a read-only contents token except CodeQL, which also needs `security-events: write` to publish SARIF. The CodeQL job does not install project dependencies or execute application tests. All actions use commit SHAs. The workflow consumes no repository secrets, interpolates no PR text into shell commands and never uses `pull_request_target`.

Python package and container downloads occur during setup. At scan time Flask runs as an unprivileged user in a container with `--network none`, debug off, no published ports and a fresh catalog-only database. ZAP joins that container’s network namespace and reaches Flask on their shared loopback. The plan and startup probe name the target explicitly. No account is seeded, no form is submitted and no spider follows a link to login. [Scan harness](../../.github/ci/passive-catalog.sh) · [Scan plan](../../.github/ci/catalog-plan.yaml)

Audit and JUnit artifacts are restricted to their respective files. The ZAP artifact omits HTTP bodies, headers, evidence strings and session data. The raw report stays on the disposable runner. Artifact retention is seven days. The report links to the original jobs and retains the sanitized rule summary for portfolio review. Job timeouts bound runner use. Superseded or cancelled checks do not count as successful evidence.

For local verification, use a fresh Python 3.12 environment, install `requirements-dev.txt`, then run `python -m pip check` and `python -m pytest -q`. Run `pip-audit==2.10.1` from a separate environment with `pip-audit --strict --no-deps --disable-pip -r requirements-dev.txt`. The catalog harness is intended for a disposable Linux Docker host. GitHub hosts the heavier tools so an 8 GB Mac only needs the native Python path.
