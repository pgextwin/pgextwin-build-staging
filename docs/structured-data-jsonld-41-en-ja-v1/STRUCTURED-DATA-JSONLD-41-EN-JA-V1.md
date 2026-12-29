# [PRE-PUBLICATION DRAFT] Structured Data (JSON-LD) Direct Input (41 Items / 82 EN/JA Units)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Provides schema.org JSON-LD direct inputs for **41 items** (Approved 16 + Non-included 23 + In-progress 2 = **82 EN/JA units**).
> Grounded in `#1966` (v5), `#1967` (SEO/OGP), `#1952` (non-included 23 + in-progress 2), and `#1946` (search taxonomy). No existing open PR provides JSON-LD.
> Zero fabricated release dates, package versions, SHA-256 values, or unconfirmed PG majors. Non-included 23 and in-progress 2 use `WebPageElement` (never `SoftwareApplication`) so they are not misrepresented as included downloads.

## Summary Counts

- **Total entities**: **41** (`approved_16`: 16 / `not_included_23`: 23 / `in_progress_2`: 2)
- **Ready localized units**: **82** (**EN: 41** / **JA: 41**)
- **Remaining placeholder types**: **3**

| Placeholder | Remaining Entities | Remaining Units (EN+JA) | Reason |
| --- | ---: | ---: | --- |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 16 | 32 | Approved 16 `SoftwareApplication.softwareVersion` awaits formal build & release |
| `{{CONFIRMED_PG_MAJORS}}` | 9 | 18 | 9 approved extensions awaiting final PG major matrix confirmation |
| `{{RELEASE_DATE_UTC}}` | 16 | 32 | Approved 16 `SoftwareApplication.datePublished` awaits public Release |

## Schema Mapping

- `approved_16` (16 items / 32 units): `schema.org/SoftwareApplication` (`codeRepository` from `#1955`/`#1957`/`#1966`, `url`/`@id` from `#1962`/`#1966`, `softwareVersion` & `datePublished` kept as placeholders).
- `not_included_23` (23 items / 46 units): `schema.org/WebPageElement` (`additionalType: NonIncludedCatalogEntry`, `dateModified` and `about.url` from `#1952`, 0 placeholders).
- `in_progress_2` (2 items / 4 units: `wrappers`, `pgsodium`): `schema.org/WebPageElement` (`additionalType: InProgressCatalogEntry`, `dateModified` and `about.url` from `#1952`, 0 placeholders).

> Full 82-unit JSON-LD dataset: `structured-data-jsonld-41-en-ja-v1.json` (validated by `test_structured_data_jsonld_41_en_ja_v1.py`).
