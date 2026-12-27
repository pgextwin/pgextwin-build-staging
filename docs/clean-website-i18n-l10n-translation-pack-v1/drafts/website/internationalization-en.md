# Internationalization (i18n) Guide

How `pgextwin` handles character encodings, locale-neutral CLI inputs, and timezone clarity across international Windows environments.

## 1. Character Encoding & UTF-8

- Documentation files, catalog metadata, and structured CLI `--json` output are authored for UTF-8.
- On Windows consoles or PowerShell scripts capturing `pgextwin list --json` or `pgextwin verify DIR --json`, configure UTF-8 output encoding (`Out-File -Encoding utf8`) so non-ASCII descriptions remain intact across regional Windows code pages.

## 2. Locale-Neutral CLI Paths (`--output DIR`)

To guarantee identical behavior across all Windows system locales, `pgextwin download` enforces an ASCII-only naming contract for `--output DIR`:
- `DIR` must be a **new folder name** inside an existing parent directory.
- Only ASCII letters (`A–Z`, `a–z`), digits (`0–9`), hyphens (`-`), and underscores (`_`) are permitted, and Windows reserved device names are rejected.

## 3. Timezones & PostgreSQL Locale Settings

- `pgextwin` is non-invasive and never changes your Windows system locale, PostgreSQL database encoding, collation, or timezone settings.
- In operational logs and release notes, prefer unambiguous timestamps with explicit timezone labels (such as `UTC` or `JST`).
- Final Website automatic locale-detection behavior is TBD (`{{SITE_LOCALE_POLICY_URL}}`). See also: Localization Guide (`{{WEBSITE_LOCALIZATION_EN_URL}}`).
