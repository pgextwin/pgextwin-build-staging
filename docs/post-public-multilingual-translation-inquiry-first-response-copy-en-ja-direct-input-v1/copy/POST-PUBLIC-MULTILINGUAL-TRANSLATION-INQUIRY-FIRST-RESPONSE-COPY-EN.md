# Post-Public Multilingual / Translation Inquiry First-Response Copy (EN)

> Status: Staging draft direct-input copy (placeholder tokens remain unpopulated until formal public release verification).

## ML-01: Initial Acknowledgment & Official Language Coverage (EN/JA)

Thank you for contacting pgextwin regarding multilingual support or documentation translation. Starting with GA release {{GA_ID}} (release date: {{RELEASE_DATE}}), pgextwin officially maintains its catalog website ({{PUBLIC_CATALOG_SITE_URL}}), public documentation ({{PUBLIC_DOCS_URL}}), and release guidance in English (EN) and Japanese (JA), alongside English CLI output in {{CLI_RELEASE_TAG}}. Please also check our localization and translation reference at {{PUBLIC_TRANSLATION_GUIDE_URL}} once live.

## ML-02: Reporting Translation Errors, Terminology Mismatches & Broken Links

If you spot a mistranslation, inconsistent technical term, missing section, or broken language-switcher link between EN and JA pages, please share:

1. The exact page URL or repository file path and section heading.
2. The current phrasing and your suggested correction (noting whether it affects EN, JA, or both).
3. Any CLI message or flag description involved (including your CLI tag such as {{CLI_RELEASE_TAG}}, if applicable).
4. Whether the discrepancy changes technical meaning, commands, or security/verification steps.

## ML-03: Additional Language Requests & Community Localization Scope

We welcome interest in additional languages beyond EN and JA. Because maintaining accuracy across release updates requires ongoing review, new language tracks are evaluated based on maintenance sustainability rather than one-time machine translation. You can share language demand or discuss community localization workflows in GitHub Discussions ({{DISCUSSIONS_URL}}) and review our published guidance at {{PUBLIC_TRANSLATION_GUIDE_URL}}.

## ML-04: Canonical Source Reference & Upstream Extension Documentation

When a subtle discrepancy appears between localized documentation pages, the technical behavior verified in the canonical release artifacts ({{GA_ID}} / {{CLI_RELEASE_TAG}}) and English technical specification takes precedence until the translation is synchronized. Please note that documentation hosted by upstream PostgreSQL extension authors is maintained by each upstream project, so translation requests for upstream READMEs should be directed to the respective upstream repository.

## ML-05: No Personal Email, Official GitHub Channels & Security Boundary

pgextwin does not publish or accept inquiries via personal email addresses. Please use the official GitHub channels below so translation improvements and language requests remain visible and trackable:

- Website, catalog & documentation translation issues: {{PUBLIC_CATALOG_ISSUES_URL}}
- CLI message & build documentation wording issues: {{PUBLIC_BUILD_ISSUES_URL}}
- General localization questions and additional language discussions: {{DISCUSSIONS_URL}}
- Localization / translation guide: {{PUBLIC_TRANSLATION_GUIDE_URL}}

If your report concerns a security vulnerability rather than a translation or language matter, please submit it confidentially via GitHub Private Vulnerability Reporting at {{SECURITY_ADVISORY_URL}} (initial response target: within 7 days on a best-effort basis).

## ML-06: Review Flow, Contribution Guidance & Post-Release Availability

Once your report or pull request is submitted through the official GitHub channel, we verify technical accuracy across EN and JA copies, prioritize fixes that affect install or verification instructions, and post updates directly on the tracking thread. Note that live documentation links and public issue tracking apply starting on {{RELEASE_DATE}}.
