# Pre-Application Readiness Batch 10 (Required 54/68 → 60/68): Use Cases / CLI Examples / Operational Recipes (EN/JA)

This pack completes **Batch 10** of pre-application readiness (`適用前整備`) for the 68 required public documents (`54/68 → 60/68`, numerator `+6`), advancing directly through `theme_index` 28–30 of `required-68-docs-apply-manifest-skeleton.json` (`v8`, `#1391`) and Docs Hub (`#1374`) — all sourced from PR `#1329`:

1. **Use Cases** (`drafts/website/use-cases-en.md`, `drafts/website/use-cases-ja.md`) — source draft: PR `#1329`
2. **CLI Examples** (`drafts/website/examples-en.md`, `drafts/website/examples-ja.md`) — source draft: PR `#1329`
3. **Operational Recipes** (`drafts/website/recipes-en.md`, `drafts/website/recipes-ja.md`) — source draft: PR `#1329`

This pack replaces ungrounded URL placeholders with verified document filenames, aligns all commands with `pgextwin.catalog.feed/v1` and CLI 1.0, and updates `required-68-docs-apply-manifest-skeleton.json` (`v9`) to reflect `60/68` ready (`6` each in Batches 01–10 + `8` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch10-apply-index.json` — Machine-readable Batch 10 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v9`: `60/68` ready, `8/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/use-cases-en.md` / `drafts/website/use-cases-ja.md`
- `drafts/website/examples-en.md` / `drafts/website/examples-ja.md`
- `drafts/website/recipes-en.md` / `drafts/website/recipes-ja.md`
- `test_clean_docs_preapply_batch10.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch10-usecases-ex-rec-v1/test_clean_docs_preapply_batch10.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
