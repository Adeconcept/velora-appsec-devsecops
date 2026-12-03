# Milestone 5 Kali Firefox screenshot review

**Project:** Velora Secure Commerce, PR #5  
**Analyst-reported tested application revision:** `9c4daba8c544aed05596ab40687ebc562ebd657a` (the chat UI showed F01 through F09 selected as PASS; the screenshot itself does not display a commit hash).  
**Date:** December 3, 2026, screenshot timestamps 19:47 to 19:54 local desktop time.  
**Environment:** Kali Linux, Firefox, Flask on `127.0.0.1:5051`; actual Firefox version not visible in submitted images.

## Evidence available

1. `M5-F01-F08-terminal-public-200-private-401-headers.webp`: terminal `curl` shows `HTTP/1.1 200 OK` for `/` and `HTTP/1.1 401 UNAUTHORIZED` for `/profile`, both with `Content-Security-Policy: default-src 'none'; style-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`, `X-Frame-Options: DENY`, and `X-Content-Type-Options: nosniff`. Private `/profile` also has `Cache-Control: no-store`. This confirms actual local HTTP header behavior; it does not establish deployment/proxy security.
2. `M5-F03-F04-F08-firefox-login-profile-logout-statuses.webp`: Firefox displays the `401 Unauthorized` page at `/profile`; the preserved Network panel shows `POST /login 303`, `POST /profile 303`, `POST /logout 303`, and `GET /profile 401`. It shows request success/rejection statuses, but not the post-edit profile state or a timed session expiration.
3. `M5-F06-firefox-fulfillment-303-shipped-css-200.webp`: Firefox's Operations fulfillment page shows `VC-1001` as `shipped` and `VC-1002` as `processing`; Network lists `POST /admin/orders/1/ship 303`, `GET /admin/orders 200`, and `/static/catalog.css 200`. Supports fulfillment and visible styling. Does not show the customer-side order read-back.

## Browser policy observation requiring accurate wording

The Firefox Network panels also visibly show an attempted `favicon.ico` request blocked with the label `CSP`. Given Velora's restrictive `default-src 'none'` and no expected favicon, this appears to be a browser icon resource being blocked, not evidence that required CSS, forms or order flows failed. Do **not** claim the Console was free of all CSP warnings or that Firefox compatibility is universally verified. Note that required stylesheet and tested business actions still worked. If browser icon support becomes a product requirement, evaluate a local favicon and the smallest policy allowance rather than weakening the CSP just to get a green screenshot.

## Source fidelity

The analyst reported PASS for all F01-F09 in the test checklist. Direct visual evidence supports only the specific statuses and state shown above. Search, product view, persisted profile value, Avery's order detail after shipment, and exact Firefox version are not captured in these images. Retain those as analyst-reported PASS without screenshot corroboration. Do not invent screenshots or imply an exact idle-timeout measurement. This is enough for a focused local workflow compatibility result if the report preserves these limits.

Before publishing the images, scan the visible pixels once more for browser account information, session credentials, CSRF values and other unrelated sensitive content. No complete bearer or form token is visibly readable in these screenshot areas. Retain only the three selected captures and the index; other redundant screenshots are unnecessary.
