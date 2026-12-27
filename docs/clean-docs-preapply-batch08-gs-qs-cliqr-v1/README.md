# Pre-Application Readiness Batch 08 (Required 42/68 → 48/68): Getting Started / Quickstart / CLI Quick Reference (EN/JA)

This pack completes **Batch 08** of pre-application readiness (`適用前整備`) for the 68 required public documents (`42/68 → 48/68`, numerator `+6`), advancing directly through `theme_index` 22–24 of `required-68-docs-apply-manifest-skeleton.json` (`v6`, `#1387`) and Docs Hub (`#1374`) — all sourced from PR `#1327`:

1. **Getting Started** (`drafts/website/getting-started-en.md`, `drafts/website/getting-started-ja.md`) — source draft: PR `#1327`
2. **Quickstart Guide** (`drafts/website/quickstart-en.md`, `drafts/website/quickstart-ja.md`) — source draft: PR `#1327`
3. **CLI Quick Reference & First-Run Checklist** (`drafts/website/cli-quick-reference-en.md`, `drafts/website/cli-quick-reference-ja.md`) — source draft: PR `#1327`

This pack fixes a corrupted UTF-8 replacement character found in PR `#1327` (`cli-quick-reference-ja.md`), replaces ungrounded URL placeholders with verified document filenames, and updates `required-68-docs-apply-manifest-skeleton.json` (`v7`) to reflect `48/68` ready (`6` each in Batches 01–08 + `20` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch08-apply-index.json` — Machine-readable Batch 08 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v7`: `48/68` ready, `20/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/getting-started-en.md` / `drafts/website/getting-started-ja.md`
- `drafts/website/quickstart-en.md` / `drafts/website/quickstart-ja.md`
- `drafts/website/cli-quick-reference-en.md` / `drafts/website/cli-quick-reference-ja.md`
- `test_clean_docs_preapply_batch08.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch08-gs-qs-cliqr-v1/test_clean_docs_preapply_batch08.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
