# Reference: Catalog & Signed Feed — pgextwin

- Language: English | [日本語](reference-catalog-feed-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version, final public feed endpoint URL, and website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1331` (`docs/clean-website-reference-api-cli-pack-v1/drafts/website/reference-catalog-feed-en.md`)

Technical reference for the `pgextwin` catalog classification axes, output folder artifacts, and signed feed proof contract (`pgextwin.catalog.feed/v1`, CLI `{{CLI_RELEASE_VERSION}}`).

## 1. Catalog Classification Dimensions

| Dimension | Flag | Valid Values | Rules |
| --- | --- | --- | --- |
| Origin | `--origin` | `central`, `external`, `standalone`, `all` | Explicit `--origin` is required for `pgextwin download --all`. |
| Category | `--category` | `extensions`, `spatial`, `tools`, `drivers` | Optional filter on `pgextwin list` and `pgextwin download --all`. |
| PostgreSQL Major | `--pg` | `15`, `16`, `17`, `18`, `19`, `all` | Numeric `--pg MAJOR` is required for single PG-bound `download NAME`; `standalone` tools are included only when no numeric major is selected. |
| Architecture | `--arch` | `x64`, `x86`, `all` | Explicit `--arch` is required for `pgextwin download --all`. |

## 2. Output Folder (`--output DIR`) Contract

- `DIR` must be a **brand-new folder name** inside an existing parent directory.
- Permitted characters: ASCII letters (`A–Z`, `a–z`), ASCII digits (`0–9`), hyphens (`-`), and underscores (`_`).
- Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) are rejected.

## 3. Download Receipt & Signed Feed Proof (`pgextwin.catalog.feed/v1`)

- Every download transfers and rechecks original file bytes.
- Both the **download receipt** and the **signed feed proof** are written into `DIR` **only when the entire requested selection succeeds**.
- Verified catalog feed format identifier: `pgextwin.catalog.feed/v1`. Final public feed endpoint URL (`{{SIGNED_FEED_ENDPOINT_URL}}`) remains undetermined prior to Phase B cutover.
- `pgextwin verify DIR` verifies the entire output directory with **no architecture filter**.

## 4. Non-Invasive Contract & Related Documents

Under the verified CLI 1.0 contract (`list`, `download`, `verify`, `--version`, `COMMAND --help`), no `pgextwin` operation installs, upgrades, or uninstalls software, modifies PostgreSQL files, Windows Registry, or databases, or defines external config files / custom `PGEXTWIN_*` environment variables.

- Bilingual pair: [リファレンス: カタログ・署名付きフィード (JA)](reference-catalog-feed-ja.md)
- Companion references: [API Reference: JSON Output & Automation](api-json-automation-en.md) | [CLI 1.0 Full Reference](cli-reference-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `concepts-en.md` | `architecture-overview-en.md` | `download-en.md` | `verify-en.md` | `VERSIONING_en.md`
