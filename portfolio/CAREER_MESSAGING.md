# Project summary for CV and interviews

## Featured project

Velora Secure Commerce is my self-directed application security portfolio. I assessed a synthetic Flask storefront in Kali, set requirements for a five-job security gate, and verified browser hardening and attributable fulfillment. Codex assisted with implementation and documentation. The repository links my manual observations to code, CI results and sanitized evidence. [Project overview](../README.md)

## CV project bullets

- Tested customer ownership, privileged actions, session handling and input rendering using Burp Suite and SQLite. Documented 11 manual cases and mapped selected controls to OWASP ASVS.
- Directed a Codex-assisted CI implementation using pytest, pip-audit, Dependency Review, CodeQL and passive ZAP. The fulfillment PR passed five required jobs and 56 tests.
- Verified browser compatibility after three missing-header rule types fell to zero in a comparable four-request passive scan. Corroborated an authorized shipment with a stored operator identity, order transition and UTC time.

## Interview introduction

My background is in product design. In Velora, I started with actions a customer or operator would recognize, like opening an order or marking it shipped. Then I checked which account could perform the action, what the server returned and what SQLite retained. That led to a concrete engineering decision: commit shipment state and its audit event together. I can show the manual evidence for a successful shipment and the automated test for a failed event insert. [Interview guide](INTERVIEW_PREP.md)
