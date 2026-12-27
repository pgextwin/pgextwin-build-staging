# Post-Public Accessibility Inquiry First-Response Copy (EN)

> Status: Staging draft direct-input copy (placeholder tokens remain unpopulated until formal public release verification).

## AC-01: Initial Acknowledgment & Accessibility Statement Reference

Thank you for contacting pgextwin with an accessibility question or usability barrier report. We aim to keep our public catalog website ({{PUBLIC_CATALOG_SITE_URL}}), documentation ({{PUBLIC_DOCS_URL}}), and CLI experience ({{CLI_RELEASE_TAG}}) usable across assistive technologies and keyboard-only workflows starting from GA release {{GA_ID}} (release date: {{RELEASE_DATE}}). Please also review our published Accessibility Statement at {{PUBLIC_ACCESSIBILITY_STATEMENT_URL}} once live.

## AC-02: Supported Scope (Website, Docs & CLI Output) & Known Limitations

Our accessibility review covers pgextwin-maintained web pages, HTML/Markdown documentation, keyboard navigation, color contrast, semantic landmarks, and structured CLI output in {{CLI_RELEASE_TAG}}. Third-party upstream extension documentation or external links hosted outside pgextwin are maintained by their respective upstream projects, though we welcome reports whenever an external link or embedded table causes navigation issues on our site.

## AC-03: Required Details Checklist for Accessibility Barrier Reports

To help us reproduce and fix the accessibility barrier accurately, please share:

1. The exact page URL, documentation section, or CLI command where the issue occurs.
2. The assistive technology, browser, terminal emulator, and operating system version you are using (for example: NVDA, JAWS, Narrator, keyboard navigation, high-contrast mode, or Windows Terminal).
3. What you expected to happen versus what actually happened (such as missing labels, focus traps, unreadable contrast, or screen-reader announcement gaps).
4. Optional screenshots, HTML snippets, or CLI output excerpts with any personal information removed.

## AC-04: Alternative Formats & Plain-Text / CLI Workaround Guidance

If a specific web layout or interactive table is difficult to navigate with your assistive setup, you can access the same documentation in plain Markdown via our public documentation portal ({{PUBLIC_DOCS_URL}}) or query extension metadata directly using the pgextwin CLI ({{CLI_RELEASE_TAG}}) in standard text or JSON output modes. Let us know if a particular guide needs a clearer plain-text summary or structural heading update.

## AC-05: No Personal Email, Official GitHub Channels & Security Boundary

pgextwin does not publish or accept inquiries via personal email addresses. Please submit accessibility reports and improvement requests through our official GitHub channels:

- Website, catalog & documentation accessibility issues: {{PUBLIC_CATALOG_ISSUES_URL}}
- CLI output & terminal accessibility issues: {{PUBLIC_BUILD_ISSUES_URL}}
- General accessibility questions and feedback: {{DISCUSSIONS_URL}}
- Accessibility Statement reference: {{PUBLIC_ACCESSIBILITY_STATEMENT_URL}}

If your report involves a security vulnerability rather than an accessibility barrier, please report it confidentially via GitHub Private Vulnerability Reporting at {{SECURITY_ADVISORY_URL}} (initial response target: within 7 days on a best-effort basis).

## AC-06: Triage Flow, Prioritization & Post-Release Availability

Once logged on GitHub Issues or Discussions, we confirm reproduction steps, prioritize keyboard and screen-reader blockers affecting core documentation or CLI usage ({{GA_ID}} / {{CLI_RELEASE_TAG}}), and share progress directly on the tracking thread. Note that live issue tracking and published documentation apply starting on {{RELEASE_DATE}}.
