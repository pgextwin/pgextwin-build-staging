# Pre-Application Readiness Batch 11 (Required 60/68 → 66/68): Reference Catalog & Signed Feed / API JSON Automation / CLI 1.0 Full Reference (EN/JA)

This pack completes **Batch 11** of pre-application readiness (`適用前整備`) for the 68 required public documents (`60/68 → 66/68`, numerator `+6`), advancing directly through `theme_index` 31–33 of `required-68-docs-apply-manifest-skeleton.json` (`v9`, `#1392`) and Docs Hub (`#1374`) — all sourced from PR `#1331`:

1. **Reference: Catalog & Signed Feed** (`drafts/website/reference-catalog-feed-en.md`, `drafts/website/reference-catalog-feed-ja.md`) — source draft: PR `#1331`
2. **API Reference: JSON Output & Automation** (`drafts/website/api-json-automation-en.md`, `drafts/website/api-json-automation-ja.md`) — source draft: PR `#1331`
3. **CLI 1.0 Full Reference** (`drafts/website/cli-reference-en.md`, `drafts/website/cli-reference-ja.md`) — source draft: PR `#1331`

This pack fixes a corrupted UTF-8 replacement character found in PR `#1331` (`api-json-automation-ja.md`), aligns all references with `pgextwin.catalog.feed/v1`, replaces ungrounded URL placeholders with verified document filenames, and updates `required-68-docs-apply-manifest-skeleton.json` (`v10`) to reflect `66/68` ready (`6` each in Batches 01–11 + `2` pending: `docs-hub`).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch11-apply-index.json` — Machine-readable Batch 11 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Updated 68-document apply-manifest skeleton (`v10`: `66/68` ready, `2/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/reference-catalog-feed-en.md` / `drafts/website/reference-catalog-feed-ja.md`
- `drafts/website/api-json-automation-en.md` / `drafts/website/api-json-automation-ja.md`
- `drafts/website/cli-reference-en.md` / `drafts/website/cli-reference-ja.md`
- `test_clean_docs_preapply_batch11.py` — Offline `unittest` verification suite (7 test cases).

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch11-feed-json-cliref-v1/test_clean_docs_preapply_batch11.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
