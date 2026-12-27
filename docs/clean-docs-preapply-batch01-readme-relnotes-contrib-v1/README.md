# Pre-Application Readiness Batch 01 (Required 0/68 → 6/68): README / Release Notes / CONTRIBUTING (EN/JA)

This pack completes **Batch 01** of pre-application readiness (`適用前整備`) for the 68 required public documents (`0/68 → 6/68`, numerator `+6`), covering the first three core themes in EN and JA:

1. **README** (`drafts/clean-build/README.md`, `drafts/clean-build/README_ja.md`) — source draft: PR `#1312`
2. **Release Notes** (`drafts/release-notes/release-notes-en.md`, `drafts/release-notes/release-notes-ja.md`) — source draft: PR `#1312` (split cleanly from combined `release-notes-en-ja.md` into bilingual pair)
3. **CONTRIBUTING** (`drafts/clean-build/CONTRIBUTING.md`, `drafts/clean-build/CONTRIBUTING_ja.md`) — source draft: PR `#1317`

## Pack Contents (10 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch01-apply-index.json` — Machine-readable apply index (`適用用索引`) listing target apply path candidates, source PRs/SHAs, readiness state, and undetermined publication fields (`null`).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption ownership map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/clean-build/README.md` / `drafts/clean-build/README_ja.md`
- `drafts/release-notes/release-notes-en.md` / `drafts/release-notes/release-notes-ja.md`
- `drafts/clean-build/CONTRIBUTING.md` / `drafts/clean-build/CONTRIBUTING_ja.md`
- `test_clean_docs_preapply_batch01.py` — Offline `unittest` verification suite (6 test cases).

## Key Pre-Application Corrections Applied

- **CLI 1.0 contract alignment**: Removed the unsupported `install` subcommand that appeared in early PR `#1312` drafts; all 6 drafts now reflect only verified CLI 1.0 commands (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`) and `pgextwin.catalog.feed/v1`.
- **Clean repository baseline update**: Updated stale baseline SHA references from `#1312` (`01b8be62...`) to the current clean-candidate snapshot (`pgextwin/build-clean-candidate` `8ce2b5d943996cf4008f69a4dd7144426b5ef084`, `pgextwin/catalog-clean-candidate` `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`).
- **Duplicate absorption**: Delegated detailed CLI guides, licensing/third-party notices, security reporting, CoC/templates, and ongoing changelog/versioning policies to their canonical owner themes (`#1317`, `#1319`, `#1321`, `#1324`, `#1326`, `#1327`, `#1331`, `#1340`, `#1342`, `#1374`).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch01-readme-relnotes-contrib-v1/test_clean_docs_preapply_batch01.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
