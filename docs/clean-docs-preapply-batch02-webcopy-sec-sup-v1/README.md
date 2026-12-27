# Pre-Application Readiness Batch 02 (Required 6/68 → 12/68): Website Copy / SECURITY / SUPPORT (EN/JA)

This pack completes **Batch 02** of pre-application readiness (`適用前整備`) for the 68 required public documents (`6/68 → 12/68`, numerator `+6`), advancing directly through the remaining themes of PR `#1312` and PR `#1317` in canonical Docs Hub (`#1374`) order:

1. **Website Copy** (`drafts/website/website-copy-en.md`, `drafts/website/website-copy-ja.md`) — source draft: PR `#1312`
2. **SECURITY** (`drafts/clean-build/SECURITY.md`, `drafts/clean-build/SECURITY_ja.md`) — source draft: PR `#1317`
3. **SUPPORT** (`drafts/clean-build/SUPPORT.md`, `drafts/clean-build/SUPPORT_ja.md`) — source draft: PR `#1317`

This pack also introduces `required-68-docs-apply-manifest-skeleton.json`, establishing the unified 68-document (`34 themes × EN/JA`) apply-manifest skeleton (`6` completed in Batch 01 `#1375` + `6` ready in Batch 02 + `56` pending pre-apply).

## Pack Contents (11 Files, New Files Only)

- `README.md` — Pack overview and verification command.
- `preapply-batch02-apply-index.json` — Machine-readable Batch 02 apply index (`適用用索引`).
- `required-68-docs-apply-manifest-skeleton.json` — Unified 68-document apply-manifest skeleton (`12/68` ready, `56/68` pending).
- `FACT-VERIFICATION-AND-DEDUP.md` — Fact-verification table (`事実照合表`), duplicate absorption map (`重複吸収表`), and cross-link / EN↔JA bilingual link matrix (`相互リンク・対訳リンク表`).
- `drafts/website/website-copy-en.md` / `drafts/website/website-copy-ja.md`
- `drafts/clean-build/SECURITY.md` / `drafts/clean-build/SECURITY_ja.md`
- `drafts/clean-build/SUPPORT.md` / `drafts/clean-build/SUPPORT_ja.md`
- `test_clean_docs_preapply_batch02.py` — Offline `unittest` verification suite (7 test cases).

## Key Pre-Application Corrections Applied

- **CLI 1.0 contract alignment**: Removed the unsupported `install` subcommand from `#1312` Website Copy and corrected "installed via CLI" wording in `#1317` SUPPORT to non-invasive staging (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, `pgextwin.catalog.feed/v1`).
- **Duplicate absorption**: Delegated FAQ/Troubleshooting details to `#1319`, Release Notes to `#1375`, and PR/Contribution rules to `#1375` (`CONTRIBUTING`), while preserving SEO pairing (`#1307`, `noindex` until Phase B cutover) and the verified `Non-included (29 items)` transition rule.

## Verification

```bash
python3 -m unittest docs/clean-docs-preapply-batch02-webcopy-sec-sup-v1/test_clean_docs_preapply_batch02.py -v
```

## Guardrails

- Draft PR rehearsal only; no existing files modified; no new free-theme drafts added.
- No formal inclusion, publication, signing, merging, workflow dispatch, repository operations, or upstream submission performed. Phase B remains `0/2`.
