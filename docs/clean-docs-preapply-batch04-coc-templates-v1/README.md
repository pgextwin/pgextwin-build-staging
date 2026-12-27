# Pre-Application Readiness Batch 04 (Required 18/68 → 24/68): Code of Conduct / Issue Templates / Pull Request Template (EN/JA)

This pack completes **Batch 04** of pre-application readiness (`適用前整備`) for the 68 required public documents (`18/68 → 24/68`, numerator `+6`), advancing directly through `theme_index` 10–12 of `required-68-docs-apply-manifest-skeleton.json` (`#1380`) and Docs Hub (`#1374`) — all sourced from PR `#1321`:

1. **Code of Conduct** (`drafts/CODE_OF_CONDUCT.md`, `drafts/CODE_OF_CONDUCT_ja.md`) — source draft: PR `#1321`
2. **Issue Templates (Bug Report & Feature/Extension Request)** (`drafts/ISSUE_TEMPLATE/issue-templates-en.md`, `drafts/ISSUE_TEMPLATE/issue-templates-ja.md`) — source drafts: PR `#1321` (`bug_report_en/ja.md` & `feature_request_en/ja.md`)
3. **Pull Request Template** (`drafts/PULL_REQUEST_TEMPLATE_en.md`, `drafts/PULL_REQUEST_TEMPLATE_ja.md`) — source draft: PR `#1321`

This pack also updates `required-68-docs-apply-manifest-skeleton.json` (`v3`) to reflect `24/68` ready (`6` in Batch 01 `#1375` + `6` in Batch 02 `#1378` + `6` in Batch 03 `#1380` + `6` in Batch 04 + `44` pending).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch04-apply-index.json` — Machine-readable Batch 04 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v3`: `24/68` ready, `44/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/CODE_OF_CONDUCT.md` / `drafts/CODE_OF_CONDUCT_ja.md`
- `drafts/ISSUE_TEMPLATE/issue-templates-en.md` / `drafts/ISSUE_TEMPLATE/issue-templates-ja.md`
- `drafts/PULL_REQUEST_TEMPLATE_en.md` / `drafts/PULL_REQUEST_TEMPLATE_ja.md`
- `test_clean_docs_preapply_batch04.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch04-coc-templates-v1/test_clean_docs_preapply_batch04.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
