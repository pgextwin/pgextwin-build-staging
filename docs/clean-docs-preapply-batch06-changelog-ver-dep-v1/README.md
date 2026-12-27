# Pre-Application Readiness Batch 06 (Required 30/68 → 36/68): Changelog / Versioning Policy / Deprecation Policy (EN/JA)

This pack completes **Batch 06** of pre-application readiness (`適用前整備`) for the 68 required public documents (`30/68 → 36/68`, numerator `+6`), advancing directly through `theme_index` 16–18 of `required-68-docs-apply-manifest-skeleton.json` (`#1385`) and Docs Hub (`#1374`) — all sourced from PR `#1324`:

1. **Changelog** (`drafts/CHANGELOG_en.md`, `drafts/CHANGELOG_ja.md`) — source draft: PR `#1324`
2. **Versioning Policy** (`drafts/VERSIONING_en.md`, `drafts/VERSIONING_ja.md`) — source draft: PR `#1324`
3. **Deprecation & End-of-Life Policy** (`drafts/DEPRECATION_en.md`, `drafts/DEPRECATION_ja.md`) — source draft: PR `#1324`

This pack also updates `required-68-docs-apply-manifest-skeleton.json` (`v5`) to reflect `36/68` ready (`6` each in Batches 01–06 + `32` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch06-apply-index.json` — Machine-readable Batch 06 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v5`: `36/68` ready, `32/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/CHANGELOG_en.md` / `drafts/CHANGELOG_ja.md`
- `drafts/VERSIONING_en.md` / `drafts/VERSIONING_ja.md`
- `drafts/DEPRECATION_en.md` / `drafts/DEPRECATION_ja.md`
- `test_clean_docs_preapply_batch06.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch06-changelog-ver-dep-v1/test_clean_docs_preapply_batch06.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
