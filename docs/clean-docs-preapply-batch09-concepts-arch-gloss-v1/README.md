# Pre-Application Readiness Batch 09 (Required 48/68 → 54/68): Core Concepts / Architecture Overview / Glossary (EN/JA)

This pack completes **Batch 09** of pre-application readiness (`適用前整備`) for the 68 required public documents (`48/68 → 54/68`, numerator `+6`), advancing directly through `theme_index` 25–27 of `required-68-docs-apply-manifest-skeleton.json` (`v7`, `#1389`) and Docs Hub (`#1374`) — all sourced from PR `#1328`:

1. **Core Concepts** (`drafts/website/concepts-en.md`, `drafts/website/concepts-ja.md`) — source draft: PR `#1328`
2. **Architecture Overview** (`drafts/website/architecture-overview-en.md`, `drafts/website/architecture-overview-ja.md`) — source draft: PR `#1328`
3. **Glossary** (`drafts/website/glossary-en.md`, `drafts/website/glossary-ja.md`) — source draft: PR `#1328`

This pack fixes a corrupted UTF-8 replacement character found in PR `#1328` (`architecture-overview-ja.md`), replaces ungrounded URL placeholders with verified document filenames, aligns H2 structure across EN/JA pairs, and updates `required-68-docs-apply-manifest-skeleton.json` (`v8`) to reflect `54/68` ready (`6` each in Batches 01–09 + `14` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch09-apply-index.json` — Machine-readable Batch 09 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v8`: `54/68` ready, `14/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/concepts-en.md` / `drafts/website/concepts-ja.md`
- `drafts/website/architecture-overview-en.md` / `drafts/website/architecture-overview-ja.md`
- `drafts/website/glossary-en.md` / `drafts/website/glossary-ja.md`
- `test_clean_docs_preapply_batch09.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch09-concepts-arch-gloss-v1/test_clean_docs_preapply_batch09.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
