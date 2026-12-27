# Post-Public Feed / Catalog Fetch Error Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens with resolution conditions until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Environment and feed-access questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), catalog index or CLI feed-client bugs in public Issues (`{{PUBLIC_CATALOG_ISSUES_URL}}` / `{{PUBLIC_BUILD_ISSUES_URL}}`), and suspected feed tampering or unexpected host injection in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in feed/catalog fetch error inquiry copy).

---

### FC-01: Feed / Catalog Fetch Error Channel Routing & Minimal Diagnostic Prompt

Thank you for reporting an error fetching the pgextwin signed catalog feed or loading the catalog website.

We do **not** publish or accept support requests via personal email addresses. Please share the following sanitized details in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or in `{{PUBLIC_CATALOG_ISSUES_URL}}` / `{{PUBLIC_BUILD_ISSUES_URL}}` for reproducible catalog or CLI feed bugs:

- **Client & Version**: CLI (`{{CLI_RELEASE_TAG}}`) command (e.g., `list`) or browser/OS accessing `{{PUBLIC_CATALOG_SITE_URL}}`
- **Target Endpoint**: Official signed feed URL (`{{PUBLIC_SIGNED_FEED_URL}}`) or catalog page path
- **Observed Error**: HTTP status code, JSON/schema parse message, or empty-list symptom (with proxy credentials and internal hostnames redacted)
- **Reference Docs**: `{{PUBLIC_DOCS_URL}}`

If you suspect feed tampering or unexpected external download URLs in the catalog response, please report privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### FC-02: CLI `list` Feed Endpoint Unreachable / DNS / GitHub Pages Outage Copy

Thank you for letting us know that the catalog feed endpoint (`{{PUBLIC_SIGNED_FEED_URL}}`) could not be reached.

To distinguish a local network block from a temporary hosting outage:
1. Check whether `{{PUBLIC_CATALOG_SITE_URL}}` loads in a standard browser on the same machine.
2. Check GitHub's official status page for any active GitHub Pages or CDN incident.
3. Confirm DNS resolution and corporate firewall rules permit HTTPS access to `{{PUBLIC_SIGNED_FEED_URL}}` for `{{CLI_RELEASE_TAG}}`.

If `{{PUBLIC_CATALOG_SITE_URL}}` is reachable in a browser while `{{CLI_RELEASE_TAG}}` fails, please share sanitized command output in GitHub Discussions (`{{DISCUSSIONS_URL}}`) or `{{PUBLIC_BUILD_ISSUES_URL}}`.

---

### FC-03: Feed JSON Parse Error, HTML Interception & Schema Version Mismatch Copy

Thank you for sharing the feed parse or schema error output.

This error typically falls into one of two cases:
- **HTML Interception by Proxy / Captive Portal**: A corporate proxy, firewall block page, or captive portal returned an HTML document instead of the signed JSON feed from `{{PUBLIC_SIGNED_FEED_URL}}`. Inspect the HTTP status/content type in your network environment.
- **Feed Schema Version Mismatch**: An older CLI binary may not support a newer catalog feed schema version. Check `{{PUBLIC_DOCS_URL}}` and confirm you are running the latest official CLI release (`{{CLI_RELEASE_TAG}}`).

If the current CLI fails to parse the live response from `{{PUBLIC_SIGNED_FEED_URL}}` on an unmodified network, please report the sanitized error message in `{{PUBLIC_BUILD_ISSUES_URL}}` or `{{PUBLIC_CATALOG_ISSUES_URL}}`.

---

### FC-04: Stale Local Feed Cache, Missing Newly Published Extension & CDN Propagation Delay Copy

Thank you for checking on a newly published extension or updated version (baseline `{{RELEASE_DATE}}`).

If a recently updated extension appears on `{{PUBLIC_CATALOG_SITE_URL}}` but not yet in `{{CLI_RELEASE_TAG}}` (or vice versa):
1. Clear any locally cached catalog feed file and re-run the CLI feed refresh against `{{PUBLIC_SIGNED_FEED_URL}}`.
2. Allow a short window for GitHub Pages / CDN edge cache propagation after a fresh release.
3. Confirm the extension is marked as included for your target PostgreSQL major version on `{{PUBLIC_CATALOG_SITE_URL}}`.

If the discrepancy persists after clearing local cache and waiting for CDN propagation, please report the extension name and version in `{{PUBLIC_CATALOG_ISSUES_URL}}`.

---

### FC-05: Catalog Website Index, Search Filter & EN/JA Language Switch Load Error Copy

Thank you for reporting a catalog website loading or search issue on `{{PUBLIC_CATALOG_SITE_URL}}`.

Because the catalog site is a static web page that loads index data in the browser:
1. Perform a hard reload (bypassing browser cache) and check whether the extension list and search index finish loading.
2. Temporarily test with strict script or JSON-fetch blockers disabled for `{{PUBLIC_CATALOG_SITE_URL}}`.
3. If an EN/JA page switch or extension link returns 404 or fails to render, please open an issue at `{{PUBLIC_CATALOG_ISSUES_URL}}` with the exact page path and browser version (see `{{PUBLIC_DOCS_URL}}`).

---

### FC-06: Feed Integrity Anomaly / Unexpected Endpoint Content Security Escalation Copy

Thank you for alerting us to unexpected feed metadata or suspicious download URLs returned by `{{PUBLIC_SIGNED_FEED_URL}}` or `{{PUBLIC_CATALOG_SITE_URL}}`.

If you have ruled out local proxy or captive-portal interception and still observe unexpected external hosts or altered feed contents (baseline `{{RELEASE_DATE}}`):
1. Do **not** download or install any package referenced by the suspicious response.
2. Preserve the requested URL, HTTP status/headers (with private tokens removed), and a sanitized excerpt or SHA-256 hash of the received feed payload.
3. Submit the report privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`), where we target an initial response **within 7 days (best effort)** and do not use personal email addresses.
