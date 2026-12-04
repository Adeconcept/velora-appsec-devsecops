# Browser security hardening and DAST remediation

The catalog loads one same-origin stylesheet. Customers and Operations submit ordinary forms. None of the tested workflows requires scripts or framing. That inventory supported a restrictive policy across the Flask app, including the public catalog and error responses. An account-only hook would have missed the public routes where ZAP raised the alerts. [Application factory](../velora/__init__.py) · [Design and technical report](../reports/milestone-5-browser-hardening.md)

The enforced CSP denies fetches by default, permits same-origin styles and form submissions, and denies base URL overrides and framing. The app also sends `X-Frame-Options: DENY` and `X-Content-Type-Options: nosniff`. Nine new pytest cases cover representative public and private pages, CSS, redirects and errors, bringing the suite at this revision to 52.

| Passive ZAP rule | Before | After |
|---|---:|---:|
| Missing CSP | 3 | 0 |
| Missing framing protection | 2 | 0 |
| Missing nosniff | 4 | 0 |
| Development-server version disclosure | 4 | 4 |
| Reflected HTML attribute, informational | 1 | 1 |

Both runs used ZAP 2.17.1 with the same pinned image, passive rules and four public GETs. No rule was suppressed. The version header needs evaluation at the eventual serving layer. The earlier raw HTML checks support the informational classification for the reflected search attribute. [Baseline scan](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/46985521399/job/143838059719) · [Scan at the Firefox-tested revision](https://github.com/Adeconcept/velora-appsec-devsecops/actions/runs/47131085365/job/144340640436)

I ran nine compatibility checks in Kali Firefox. The retained captures show the public 200 and private 401 with the policy headers, the stylesheet loading, form redirects and VC-1001 shown as shipped in the administrator queue. Firefox blocked the favicon under CSP. The tested workflows still worked. I also checked search and product details, reopened the edited profile to verify the saved value, and viewed the shipped order as its customer. I recorded those results in the checklist. The published screenshots cover the responses, styling and queue state described above. [Firefox evidence index](../evidence/manual/milestone-5/evidence-index.csv) · [Screenshot captions](../evidence/manual/milestone-5/README.md)
