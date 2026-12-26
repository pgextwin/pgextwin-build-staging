# Prepublication non-included display cutover review (8/29 → 29/29 target)

**Draft only; no merge, actual site switch, formal inclusion, publication, signing, repository operation, dispatch, or outreach.** This is the next direct review/transfer input after #928, not a second identification of the 29 entries or an upload of a private candidate page.

## Actual starting point and new input

At the read-only current public `pgextwin/catalog@main` head `69cebbe314d2f0ae44406d215c6184c30ded020b`, `site/data/not-included.json` blob `bc2182588f579ad9a0fbbe2c4c6c48f1e155ede5` contains 13 rows: 8 canonical non-included rows and 5 existing official-Windows/self-built watch notes. That is **8/29 canonical**, not 13/29. A fresh live anonymous page readback is still not established here. The existing public-safe #907 canonical blob `a4d0cb83b164ea29d2db0743975a04c89134264f` already has all 29 IDs and exactly five fields (id, bilingual displayName/reason, review date, official URL). #1067 completes the 8+4+6+11 distinct-ID presentation intake but is not a deployed website; do not add arbitrary three/eleven or refresh the canonical date from an unmerged draft.

#927 already rendered separate 29+5 in both languages, and #928 already connected that view to the actual retained private central 63/296 candidate and its offline parity renderer. This delta adds **four exact before/after cutover review transfers and their forward/reverse preimage hashes** from the actual current-source renderer/tracked README blocks to the actual #928 private candidate preview fragments. No full private candidate page, registry or ledger is exported; these fragments contain only the existing public display inputs.

| Surface | Actual current canonical/watch rows | Actual private candidate preview | New cutover review diff |
|---|---:|---:|---|
| English HTML panel | 8+5 | 29+5 | [diff](en-not-included-panel.html.diff) |
| Japanese HTML panel | 8+5 | 29+5 | [diff](ja-not-included-panel.html.diff) |
| English README marker | 8+5 | 29+5 | [diff](en-not-included-readme.md.diff) |
| Japanese README marker | 8+5 | 29+5 | [diff](ja-not-included-readme.md.diff) |

**New direct cutover review surfaces: 0/4 → 4/4** (real paired reversible differences). Canonical display input preparation remains 29/29; the preview contains all +21 distinct missing canonical entries, while the 5 watch entries remain separate and never count toward 29. Actual public display remains the prior 8/29 canonical-source checkpoint; the conditional post-switch target is 8/29 → 29/29 (+21), only after an approved actual release and anonymous verification. Formal binding 0/296.

The tracked current README blobs were verified exactly: `README.md` = `52b5aa0eb73058f62173be23df28d356509585d8`, `README_ja.md` = `cdaf0fea55b5f962588e2e1361896c1283bc2f2d`. Old README marker blocks match the unchanged actual sync function; old HTML comes from the unchanged actual public renderer. New fragments are extracted from actual #928 private candidate renderer output, not hand-written. [Manifest](review-manifest.json) records all four old/new and diff SHA-256/byte counts. The diff labels are fragment-only (`old-reference/` and `candidate-review/`), intentionally **not apply paths** against the current public catalog. They retain the private-preview wording/detail links pending the approved production contract. Do not `git apply` these to the old live site or remove the private preview's noindex.

## Reproduce in the prepublication gate

From this staging draft, using the already retained old catalog/public README originals, exact #907 projection, actual reviewed private candidate and original central ledger:

```sh
D="docs/not-included-23-to-26-public-safe-supplement-v1"
PYTHONDONTWRITEBYTECODE=1 python3 "$D/prepare_not_included_cutover_review.py" \
  --out "$PRIVATE_OUTPUT/cutover-review.PRIVATE" \
  --candidate-repo "$PRIVATE_NEW_CATALOG_CLI_CANDIDATE" \
  --central-ledger "$PRIVATE_ORIGINAL_CENTRAL_LEDGER" \
  --projection "$D/not-included-29.public-projection.json" \
  --renderer "$RETAINED_OLD_CATALOG/scripts/build_pages.py" \
  --ui "$RETAINED_OLD_CATALOG/site/i18n/ui.json" \
  --old-catalog "$RETAINED_OLD_CATALOG" \
  --old-readme-en "$RETAINED_OLD_CATALOG_README_EN" \
  --old-readme-ja "$RETAINED_OLD_CATALOG_README_JA"
```

The tool uses existing #927 and #928 rather than a new renderer/checker or validator change; the old catalog policy validator remains unchanged. It creates four review diffs only in a new isolated output directory, after invoking the private candidate render in a deleted temporary directory. It checks exact pre/post fragments and reversible replacement in memory, not an actual site update.

Actual local execution: **4/4** forward/reverse exact review differences and #928 regression **6/6 PASS** using the actual retained parity candidate, central source ledger, and public old catalog; central 63/296, no overlap, JA/EN detail/filter/README parity and private-feed refusal unchanged. Tested all original inputs remain unchanged. The review fragments were generated without new site acquisition or candidate mutation.

## Actual switch steps — not executed by this PR

1. **Before operation:** owner separately adopts the new split presentation contract, exact review-date UI, and cutover; retain old source, display/rollback evidence, and validated legacy v1 route. The old `site/data/not-included.json` and its `scripts/build_pages.py::validate_not_included_config` plus `scripts/sync_not_included_readme.py::validate_against_catalog` assume the original two tiers. Directly putting 29 into that old config fails the existing policy; do not force it through or invent tier classifications.
2. **Authorized new clean Catalog candidate:** use reviewed #928 actual new central registry source, reconcile approved external/standalone routes against #935/#937/#948 (actual adoption still separate), clean repository IDs/trust roots, and source-level **new split display contract**. The canonical five-field projection is a separate display source; validate the watch notes from the actual adopted official-provider/direct-get policy instead of counting them as non-included. Select the approved production render hook and README sync hook together. Keep the old legacy renderer/validator on its legacy path. These are actual source/route adoption dependencies; a preview fragment itself does not make the production pipeline valid.
3. **Prepublication actual target build, no public switch yet:** regenerate on the reviewed actual new catalog source, produce JA/EN pages and README marker blocks, compare the 29 IDs, public fields and separately validated watch notes to these review fragments. Adapt only approved final labels and actual verified final detail URLs; ensure every link resolves, central package cards/filters/PG slots and signed registry/CLI scope unchanged outside intended adoption. Do not copy whole private preview pages or substitute old site source for the new catalog. Do not apply if target originals differ from the verified preimages; generate and review the relevant target delta instead.
4. **After separately authorized formal publication:** read back actual anonymous JA/EN pages and README, count canonical IDs by exact set (29/29, duplicate 0), check separate notes without inflating count, links, data and readback parity. Only then record actual displayed +21 (8/29 → 29/29). If readback fails, do not mark switched; use the already approved rollback path rather than weakening validation. The reversible review diffs give exact old/new fragment evidence but no rollback authorization.

Blocking actual display transition: owner cutover/display contract adoption, actual clean Catalog/CLI registry with agreed central/noncentral route mappings and real external/standalone adoption decision, formal release/site operation and anonymous readback. All IDs and public display inputs are already present; no owner ID supply is requested. #1069 owner form and separate latest operations remain unchanged.
