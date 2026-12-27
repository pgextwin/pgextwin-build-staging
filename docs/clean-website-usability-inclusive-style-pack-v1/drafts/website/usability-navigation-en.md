# Usability and Information Architecture Guide

This guide defines the navigation hierarchy, task-first content layout, and searchability conventions for the **pgextwin** Website so Windows PostgreSQL administrators can locate exact answers quickly.

## Task-First Information Architecture

Organize public Website documentation around the core tasks supported by the non-invasive **pgextwin** CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, and `--version`):

- **Start and Orient**: Getting Started, Quickstart, Concepts, and Glossary for first-time readers.
- **Retrieve and Verify**: Download/Verify workflows, Offline/Air-Gapped staging, Proxy/Networking, and Settings Reference.
- **Operate and Troubleshoot**: Operations Runbook, Incident Response, Maintenance, Error Messages, and Known Limitations.
- **Governance and Trust**: Licensing/Third-party Notices, Security Policy, Supply-Chain Audit, Versioning, and Deprecation Policy.

## Navigation and Wayfinding Rules

- **Consistent EN/JA structure**: Maintain matching section order, heading hierarchy, and URL slugs between English (`en`) and Japanese (`ja`) pages so language switching keeps readers in the same context.
- **Clear entry points**: Place a single primary path from the home page to Getting Started (`{{GETTING_STARTED_GUIDE_URL}}`), CLI Reference (`{{CLI_REFERENCE_GUIDE_URL}}`), and Download/Verify (`{{DOWNLOAD_VERIFY_GUIDE_URL}}`).
- **Descriptive links**: Use explicit link text that names the destination topic (for example, "Error Messages and Diagnostics") rather than vague labels such as "click here".
- **Shallow depth**: Keep every core guide reachable within a small number of clicks from the top navigation or documentation index (exact navigation taxonomy to be confirmed at post-G1 site integration).

## Searchability and Scannability

- Lead every page with a one-sentence summary stating the scope and target audience.
- Use concise headings (`##`, `###`) and short paragraphs so command examples (`pgextwin list`, `pgextwin download`, `pgextwin verify`) stand out clearly.
- Keep copy-pasteable PowerShell examples self-contained with explicit flags (`--pg`, `--arch`, `--origin`, `--output`, `--json`).

## Related Guides

- Accessibility statement and technical accessibility standards: `{{ACCESSIBILITY_GUIDE_URL}}`
- Inclusive design and plain-language guidelines: `{{INCLUSIVE_DESIGN_GUIDE_URL}}`
- Documentation style and brand voice: `{{DOCUMENTATION_STYLE_GUIDE_URL}}`
- Discoverability and internal linking: `{{DISCOVERABILITY_INDEXING_GUIDE_URL}}`
