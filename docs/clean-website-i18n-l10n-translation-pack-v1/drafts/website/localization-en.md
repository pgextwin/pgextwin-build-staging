# Localization (l10n) Guide

Conventions for regional and language-specific presentation across the `pgextwin` Website and public documentation.

## 1. Supported Documentation Languages

- Primary supported languages are **English (`en`)** and **Japanese (`ja`)**, maintained with 1:1 page parity.
- Support for additional languages beyond EN/JA is currently undetermined / to be confirmed (`{{ADDITIONAL_LOCALES_STATUS}}`).

## 2. Keeping Technical Syntax Invariant

While headings, prose, and operational notes are localized for clarity in each language, technical identifiers remain identical across all locales:
- CLI commands (`pgextwin list`, `pgextwin download`, `pgextwin verify DIR`, `pgextwin COMMAND --help`, `pgextwin --version`)
- Option flags and enum values (`--origin central|external|standalone|all`, `--category extensions|spatial|tools|drivers`, `--pg MAJOR|all`, `--arch x64|x86|all`, `--output DIR`, `--json`)
- SQL keywords and PostgreSQL system views (`pg_extension`, `shared_preload_libraries`)

## 3. Date, Time, and Numeric Formatting

Use ISO-style dates (`YYYY-MM-DD`) and explicit timezone identifiers (`UTC` / `JST`) so documentation, changelogs, and issue reports remain unambiguous for both English and Japanese readers. See also: Translation Guide (`{{WEBSITE_TRANSLATION_EN_URL}}`).
