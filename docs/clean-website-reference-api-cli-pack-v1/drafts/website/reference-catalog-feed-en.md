# Reference: Catalog & Signed Feed

Technical reference for the `pgextwin` catalog classification axes, output folder artifacts, and signed feed proof contract (`{{CLI_RELEASE_VERSION}}`).

## 1. Catalog Classification Dimensions

| Dimension | Flag | Valid Values | Rules |
|---|---|---|---|
| Origin | `--origin` | `central`, `external`, `standalone`, `all` | Explicit `--origin` is required for `pgextwin download --all`. |
| Category | `--category` | `extensions`, `spatial`, `tools`, `drivers` | Optional filter on `pgextwin list` and `pgextwin download --all`. |
| PostgreSQL Major | `--pg` | `15`, `16`, `17`, `18`, `19`, `all` | Numeric `--pg MAJOR` is required for single PG-bound `download NAME`; `standalone` tools are included only when no numeric major is selected. |
| Architecture | `--arch` | `x64`, `x86`, `all` | Explicit `--arch` is required for `pgextwin download --all`. |

## 2. Output Folder (`--output DIR`) Contract

- `DIR` must be a **new folder name** inside an existing parent directory.
- Permitted characters: ASCII letters (`A–Z`, `a–z`), ASCII digits (`0–9`), hyphens (`-`), and underscores (`_`).
- Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`, etc.) are rejected.

## 3. Download Receipt & Signed Feed Proof

- Every download transfers and rechecks original file bytes.
- Both the **download receipt** and the **signed feed proof** are written into `DIR` **only when the entire requested selection succeeds**.
- Public feed schema version (`{{FEED_SCHEMA_VERSION}}`) and final public feed endpoint URL (`{{SIGNED_FEED_ENDPOINT_URL}}`) are undetermined until post-G1 publication.
- `pgextwin verify DIR` verifies the entire output directory with **no architecture filter**.

## 4. Non-Invasive Contract

No `pgextwin` operation installs, upgrades, or uninstalls software or modifies PostgreSQL files or databases. See also: API Reference (`{{WEBSITE_API_EN_URL}}`) and CLI Reference (`{{WEBSITE_CLI_REFERENCE_EN_URL}}`).
