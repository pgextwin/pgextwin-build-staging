# Pre-Application Readiness Batch 05 (Required 24/68 → 30/68): Privacy Policy / Terms of Use / Accessibility Statement (EN/JA)

This pack completes **Batch 05** of pre-application readiness (`適用前整備`) for the 68 required public documents (`24/68 → 30/68`, numerator `+6`), advancing directly through `theme_index` 13–15 of `required-68-docs-apply-manifest-skeleton.json` (`#1382`) and Docs Hub (`#1374`) — all sourced from PR `#1322`:

1. **Privacy Policy** (`drafts/website/privacy-en.md`, `drafts/website/privacy-ja.md`) — source draft: PR `#1322`
2. **Terms of Use** (`drafts/website/terms-en.md`, `drafts/website/terms-ja.md`) — source draft: PR `#1322`
3. **Accessibility Statement** (`drafts/website/accessibility-en.md`, `drafts/website/accessibility-ja.md`) — source draft: PR `#1322`

This pack also updates `required-68-docs-apply-manifest-skeleton.json` (`v4`) to reflect `30/68` ready (`6` in Batch 01 `#1375` + `6` in Batch 02 `#1378` + `6` in Batch 03 `#1380` + `6` in Batch 04 `#1382` + `6` in Batch 05 + `38` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch05-apply-index.json` — Machine-readable Batch 05 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v4`: `30/68` ready, `38/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/privacy-en.md` / `drafts/website/privacy-ja.md`
- `drafts/website/terms-en.md` / `drafts/website/terms-ja.md`
- `drafts/website/accessibility-en.md` / `drafts/website/accessibility-ja.md`
- `test_clean_docs_preapply_batch05.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch05-privacy-terms-a11y-v1/test_clean_docs_preapply_batch05.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
