# CLI Quick Reference & First-Run Checklist — pgextwin

- Language: English | [日本語](cli-quick-reference-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version and final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1327` (`docs/clean-website-getting-started-quickstart-pack-v1/drafts/website/cli-quick-reference-en.md`)

Compact reference for the verified `pgextwin` CLI 1.0 contract (`pgextwin.catalog.feed/v1`) and pre-deployment checks.

## 1. Command Synopsis

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
pgextwin verify DIR [--json]
pgextwin COMMAND --help
pgextwin --version
```

## 2. Option Reference

| Option | Allowed Values | Notes |
| --- | --- | --- |
| `--origin` | `central`, `external`, `standalone`, `all` | Required explicitly for `download --all`. |
| `--category` | `extensions`, `spatial`, `tools`, `drivers` | Optional filter for `list` and `download --all`. |
| `--pg` | `15`–`19`, `all` | Numeric `--pg MAJOR` required for single PG-bound `download NAME`; `standalone` tools included only when no numeric major is selected. |
| `--arch` | `x64`, `x86`, `all` | Required explicitly for `download --all`. |
| `--output DIR` | Brand-new folder name | ASCII letters/digits, `-`, `_` only inside an existing parent directory; no Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`). |
| `--json` | Flag | Machine-readable JSON output for automation. |

## 3. First-Run Checklist

- [ ] Confirmed `pgextwin --version` matches expected release (`{{CLI_RELEASE_VERSION}}`).
- [ ] Confirmed target PostgreSQL major version (`15`–`19`) and architecture (`x64` / `x86`) before running `pgextwin download`.
- [ ] Used a brand-new `--output DIR` folder name obeying ASCII naming rules.
- [ ] Ran `pgextwin verify DIR` (checks entire directory with no architecture filter) and confirmed verification succeeded.
- [ ] Reviewed `install-en.md` before manually copying files into PostgreSQL (`pgextwin` never installs, upgrades, or uninstalls software or alters databases, Registry, or external config files).

## 4. Related Documents

- Bilingual pair: [CLI クイックリファレンス (JA)](cli-quick-reference-ja.md)
- Companion onboarding guides: [Getting Started](getting-started-en.md) | [Quickstart Guide](quickstart-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `download-en.md` | `verify-en.md` | `install-en.md` | `upgrade-uninstall-en.md` | `VERSIONING_en.md`
