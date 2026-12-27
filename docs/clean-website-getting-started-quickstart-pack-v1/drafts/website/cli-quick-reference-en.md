# CLI Quick Reference & First-Run Checklist

Compact reference for `pgextwin` CLI 1.0 commands and pre-deployment checks.

## Command Synopsis

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
pgextwin verify DIR [--json]
pgextwin COMMAND --help
pgextwin --version
```

## Option Reference

| Option | Allowed Values | Notes |
|---|---|---|
| `--origin` | `central`, `external`, `standalone`, `all` | Required for `download --all`. |
| `--category` | `extensions`, `spatial`, `tools`, `drivers` | Optional filter for `list` and `download --all`. |
| `--pg` | `15`–`19`, `all` | Numeric `--pg MAJOR` required for single PG-bound `download NAME`; `standalone` tools included only when no numeric major is selected. |
| `--arch` | `x64`, `x86`, `all` | Required explicitly for `download --all`. |
| `--output DIR` | New folder name | ASCII letters/digits, `-`, `_` only inside an existing parent directory; no Windows reserved device names. |
| `--json` | Flag | Machine-readable JSON output for automation. |

## First-Run Checklist

- [ ] Confirmed `pgextwin --version` matches expected release (`{{CLI_RELEASE_VERSION}}`).
- [ ] Confirmed target PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`) before running `pgextwin download`.
- [ ] Used a brand-new `--output DIR` folder name obeying ASCII naming rules.
- [ ] Ran `pgextwin verify DIR` (checks entire directory with no architecture filter) and confirmed verification succeeded.
- [ ] Reviewed the Install Guide (`{{INSTALL_GUIDE_URL}}`) before manually copying files into PostgreSQL (remember: `pgextwin` never installs, upgrades, or uninstalls software or alters databases).
