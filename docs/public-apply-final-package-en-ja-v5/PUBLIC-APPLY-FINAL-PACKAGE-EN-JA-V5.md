# [PRE-PUBLICATION DRAFT] Final Public-Apply Package v5 (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Integrates `#1963` final apply package v4 (**538 units**) and `#1965` verifiable subset round 3 (**+8 units** value-replaced + **30 entries** N/A-resolved) with zero duplicates and zero conflicts.
> Human-facing copy is owned by **Gemini app Task**.
> Existing PRs untouched. Zero guessing. Deferred 7 untouched. `wrappers` maintained `in-progress`. No formal inclusion, publication, signing, merging, upstream submission, public posting, workflow dispatch, or `catalog`/`build` writes.

## Applied Direct-Input Numerator (v4 → v5)

- **Total replaced direct-input units**: **538 → 546** (**EN: 259** / **JA: 259** / **shared: 28**)
  - `#1954` (`{{CONFIRMED_PG_MAJORS}}`, 6 ext): **96** (`EN: 36` / `JA: 36` / `shared: 24`)
  - `#1955` (A confirmed URLs): **114** (`EN: 57` / `JA: 57` / `shared: 0`)
  - `#1957` (`{{UPSTREAM_REPO_URL}}` 7 + `{{CONFIRMED_IN_PROGRESS_COUNT}}` 2): **18** (`EN: 9` / `JA: 9` / `shared: 0`)
  - `#1958` (`pg_uuidv7` `{{CONFIRMED_PG_MAJORS}}` = PG15–19): **16** (`EN: 6` / `JA: 6` / `shared: 4`)
  - `#1960` (`{{UPSTREAM_VERSION}}`, 15/16 ext): **60** (`EN: 30` / `JA: 30` / `shared: 0`)
  - `#1962` (verifiable subset part 2): **234** (`EN: 117` / `JA: 117` / `shared: 0`)
  - `#1965` (verifiable subset round 3: `odbc_fdw` `{{UPSTREAM_VERSION}}=0.5.2.3` & `{{PREVIOUS_PACKAGE_TAG}}=odbc_fdw/v0.5.2.3-windows.1`): **8** (`EN: 4` / `JA: 4` / `shared: 0`; plus 30 new-extension entries N/A-resolved for `{{PREVIOUS_PACKAGE_TAG}}`, 0 units counted)
- **Entries with applied replacements**: **114 / 137** (unchanged from v4; both `odbc_fdw` entries were already applied in v4)
- **Entries with (B) remaining**: **137 / 137**
- **Remaining (B) placeholder types**: **12 → 10** (eliminated `{{UPSTREAM_VERSION}}` and `{{PREVIOUS_PACKAGE_TAG}}`)

## Remaining (B) Placeholder Types (10)

| Placeholder | Remaining Entries | Confirmation Condition |
| --- | ---: | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | After formal signing and Release asset upload |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 63 | Confirm final PG major matrix for remaining 9 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | At formal inclusion cutover |
| `{{PG_MAJOR}}` | 11 | Multi-major or unconfirmed PG extensions (11 of 16); single major not deterministically fixed |
| `{{RELEASE_DATE_UTC}}` | 96 | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | Kept as placeholder by design |

> Full 137-entry v5 apply package: `public-apply-final-package-en-ja-v5.json` (validated by `test_public_apply_final_package_en_ja_v5.py`).
