# Pre-Application Readiness Batch 03 (Required 12/68 → 18/68): Install / FAQ / Troubleshooting (EN/JA)

This pack completes **Batch 03** of pre-application readiness (`適用前整備`) for the 68 required public documents (`12/68 → 18/68`, numerator `+6`), advancing directly through `theme_index` 7–9 of `required-68-docs-apply-manifest-skeleton.json` (`#1378`) and Docs Hub (`#1374`) — all sourced from PR `#1319`:

1. **Install** (`drafts/website/install-en.md`, `drafts/website/install-ja.md`) — source draft: PR `#1319`
2. **FAQ** (`drafts/website/faq-en.md`, `drafts/website/faq-ja.md`) — source draft: PR `#1319`
3. **Troubleshooting** (`drafts/website/troubleshooting-en.md`, `drafts/website/troubleshooting-ja.md`) — source draft: PR `#1319`

This pack also updates `required-68-docs-apply-manifest-skeleton.json` to reflect `18/68` ready (`6` in Batch 01 `#1375` + `6` in Batch 02 `#1378` + `6` in Batch 03 + `50` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch03-apply-index.json` — Machine-readable Batch 03 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`18/68` ready, `50/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/install-en.md` / `drafts/website/install-ja.md`
- `drafts/website/faq-en.md` / `drafts/website/faq-ja.md`
- `drafts/website/troubleshooting-en.md` / `drafts/website/troubleshooting-ja.md`
- `test_clean_docs_preapply_batch03.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch03-install-faq-ts-v1/test_clean_docs_preapply_batch03.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
