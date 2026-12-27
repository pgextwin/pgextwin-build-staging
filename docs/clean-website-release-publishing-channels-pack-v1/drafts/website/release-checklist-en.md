# Release Checklist Guide

Public overview of the verification checkpoints `pgextwin` completes before publishing updated packages or CLI releases (`{{CLI_RELEASE_VERSION}}`).

## 1. Binary & Slot Integrity Checks

- [ ] Target Windows binaries match their declared PostgreSQL major version (`15`–`19`) and architecture (`x64` / `x86`).
- [ ] Package metadata is aligned across origin (`central`, `external`, `standalone`) and category (`extensions`, `spatial`, `tools`, `drivers`).

## 2. Licensing & Attribution Verification

- [ ] Upstream license and attribution records are verified per extension and per version (entries with missing or contradictory licensing remain excluded / on HOLD; see Licensing Guide: `{{LICENSING_GUIDE_URL}}`).

## 3. End-to-End Signed Feed & Client Verification

- [ ] `pgextwin list` reflects the published catalog entries accurately.
- [ ] `pgextwin download` into a new ASCII `--output DIR` folder transfers and rechecks original bytes and writes both the receipt and signed feed proof upon full completion.
- [ ] `pgextwin verify DIR [--json]` passes across the entire directory with no architecture filter.

## 4. Documentation & Release Notes Parity

- [ ] English and Japanese Release Notes (`{{RELEASE_NOTES_URL}}`) and Changelog (`{{CHANGELOG_URL}}`) are updated together before publication (see Publishing Guide: `{{WEBSITE_PUBLISHING_EN_URL}}`).
