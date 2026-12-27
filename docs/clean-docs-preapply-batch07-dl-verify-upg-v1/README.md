# Pre-Application Readiness Batch 07 (Required 36/68 → 42/68): Download / Verify / Upgrade & Uninstall (EN/JA)

This pack completes **Batch 07** of pre-application readiness (`適用前整備`) for the 68 required public documents (`36/68 → 42/68`, numerator `+6`), advancing directly through `theme_index` 19–21 of `required-68-docs-apply-manifest-skeleton.json` (`v5`, `#1386`) and Docs Hub (`#1374`) — all sourced from PR `#1326`:

1. **Download Guide** (`drafts/website/download-en.md`, `drafts/website/download-ja.md`) — source draft: PR `#1326`
2. **Verify Guide** (`drafts/website/verify-en.md`, `drafts/website/verify-ja.md`) — source draft: PR `#1326`
3. **Upgrade & Uninstall Guide** (`drafts/website/upgrade-uninstall-en.md`, `drafts/website/upgrade-uninstall-ja.md`) — source draft: PR `#1326`

This pack fixes two corrupted UTF-8 replacement characters found in PR `#1326` (`verify-ja.md` and `upgrade-uninstall-ja.md`), replaces ungrounded URL placeholders with verified document filenames, and updates `required-68-docs-apply-manifest-skeleton.json` (`v6`) to reflect `42/68` ready (`6` each in Batches 01–07 + `26` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch07-apply-index.json` — Machine-readable Batch 07 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v6`: `42/68` ready, `26/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/download-en.md` / `drafts/website/download-ja.md`
- `drafts/website/verify-en.md` / `drafts/website/verify-ja.md`
- `drafts/website/upgrade-uninstall-en.md` / `drafts/website/upgrade-uninstall-ja.md`
- `test_clean_docs_preapply_batch07.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch07-dl-verify-upg-v1/test_clean_docs_preapply_batch07.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
