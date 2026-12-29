# [PRE-PUBLICATION DRAFT] OGP / Twitter Card Delta Direct Input (41 Items / 82 EN/JA Units)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Covers **only** the OGP / Twitter Card metadata fields not covered by `#1967` (`og:type`, `og:site_name`, `og:url`, `og:locale`, `og:locale:alternate`, `og:image`, `og:image:alt`, `twitter:card`, `twitter:image`, `twitter:image:alt`).
> `og:title`, `og:description`, `twitter:title`, and `twitter:description` are **not recreated** and are referenced from `#1967` (`inheritedFrom1967`).
> Grounded in published `pgextwin/catalog` (`og:type=website`, `og:site_name=pgextwin`; `site/assets/` has no OGP image yet) and `#1967`/`#1968`/`#1969`/`#1966`/`#1952`.
> No formal inclusion, publication, signing, merging, upstream submission, external registration, or `catalog`/`build` writes.

## Summary Counts

- **Total entities**: **41** (`approved_16`: 16 / `not_included_23`: 23 / `in_progress_2`: 2)
- **Ready delta units**: **82** (**EN: 41** / **JA: 41**)
- **Fields covered in this delta pack**: `og:type` (`website`), `og:site_name` (`pgextwin`), `og:url`, `og:locale` (`en_US`/`ja_JP`), `og:locale:alternate`, `og:image` (`{{OG_IMAGE_URL}}`), `og:image:alt`, `twitter:card` (`summary`), `twitter:image` (`{{OG_IMAGE_URL}}`), `twitter:image:alt`
- **Fields inherited from `#1967` (not duplicated)**: `og:title`, `og:description`, `twitter:title`, `twitter:description`

## Remaining Placeholders (1 Type)

| Placeholder | Remaining Entities | Remaining Units (EN+JA) | Reason |
| --- | ---: | ---: | --- |
| `{{OG_IMAGE_URL}}` | 41 | 82 | `pgextwin/catalog` `site/assets/` has no OGP image asset yet (`filter.js`, `styles.css` only); used by `og:image` and `twitter:image` |

> **Twitter Card note**: `twitter:card` is set to `summary` so tags remain valid before an OGP image is published; switch to `summary_large_image` once `{{OG_IMAGE_URL}}` is finalized with a 1.91:1 banner asset.

> Full 82-unit delta dataset: `ogp-twitter-card-delta-41-en-ja-v1.json` (validated by `test_ogp_twitter_card_delta_41_en_ja_v1.py`).
