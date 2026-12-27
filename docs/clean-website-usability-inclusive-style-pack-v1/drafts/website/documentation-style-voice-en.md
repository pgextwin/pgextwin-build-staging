# Documentation Style and Brand Voice Guide

This guide defines the editorial tone, formatting conventions, and factual accuracy rules for writing and reviewing public **pgextwin** documentation.

## Voice and Tone

- **Calm, factual, and transparent**: Write for working database and Windows administrators. Explain trade-offs, boundaries, and verification steps directly without marketing hype or exaggerated claims.
- **Safety and accuracy first**: Clearly distinguish between what `pgextwin` verifies (signed catalog feed, original-byte downloads, whole-directory `verify`) and what remains the administrator's responsibility (PostgreSQL deployment, backups, and service restarts).

## Formatting and Technical Notation

- **Code and CLI tokens**: Wrap commands (`pgextwin list`), flags (`--json`), paths, and literal values (`central`, `x64`, `15`–`19`) in inline code formatting.
- **Placeholders**: Use uppercase angle-bracket tokens inside command examples (for example, `<NAME>`, `<MAJOR>`, `<DIR>`) and double-brace uppercase tokens (for example, `{{...}}`) only for tracked pre-publication template variables.
- **Headings and lists**: Use sentence-style or consistent title-style headings without skipping levels (`#` → `##` → `###`), numbered lists for sequential steps, and bullet lists for unordered criteria.

## Factual Verification Rules Before Publication

1. **Zero fabricated specifics**: Never invent URLs, CLI subcommands, environment variables, release dates, version numbers, or SHA-256 hashes.
2. **CLI 1.0 contract check**: Confirm every command example uses only `list`, `download`, `verify`, `COMMAND --help`, or `--version` and respects `--output DIR` naming rules.
3. **EN/JA parity check**: Verify that English and Japanese drafts share identical technical meaning, heading counts, and placeholder coverage before publishing.

## Related Guides

- Usability and information architecture: `{{USABILITY_NAVIGATION_GUIDE_URL}}`
- Inclusive design and plain language: `{{INCLUSIVE_DESIGN_GUIDE_URL}}`
- Contributing to documentation: `{{CONTRIBUTING_GUIDE_URL}}`
- Internationalization and translation guide: `{{I18N_GUIDE_URL}}`
