# Frozen-`095ebfc6` Formal-296 Formal-Inclusion Catalog-v4 Application Patch Direct-Input Pack

**DRAFT ONLY / NO FORMAL INCLUSION / NO PUBLICATION / NO SIGNING / NO MERGE / NO DISPATCH / FROZEN HEAD `095ebfc6` UNCHANGED.**

## Numerator Impact
- **Frozen-`095ebfc6` formal-296 formal-inclusion catalog-patch direct-input coverage**: **`0/296 -> 296/296` (`+296` across `63` extensions)**
- **Unchanged formal/actual counts (strictly `0`)**: `formalIntegrationCount = 0/296`, `formalPublishedCount = 0/296`, `formalSignedCount = 0/296`, `dispatchExecutedCount = 0/296`, `upstreamSentCount = 0/79`.

## Priority Evaluation & Non-Duplication
- **(a) NOTICE final individual determinations (`6/83 -> (6+n)/83`)**: `n = 0` (`pgextwin/private-prep` remains at `18/18` completed runs on frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`; `#930` NOTICE-bound ready batch not restarted).
- **(b) Non-listed actual-display public-export (`8/29 -> 29/29`)**: All 21 remaining non-listed slots (`8/29 -> 29/29`) are already covered in open draft PR `#1100` (`pg_stat_kcache` is outside those 21 remaining slots).
- **(c) SEO external measures (`0/6 -> 6/6`)**: Already covered 6/6 in open draft PRs `#1093` and `#1103`.
- **(d) `plpgsql` formal determination dispatch-ready inputs (`0/5 -> 5/5`)**: Already covered 5/5 in open draft PRs `#1075` and `#1116`.
- **(e) Largest non-duplicate direct-input pack (`0/296 -> 296/296`, `+296`)**: Ready-to-apply per-slot catalog-v4 `UPSERT_SLOT_ENTRY` JSON patches for all 296 slots across 63 extensions — zero overlap with `#1087`, `#1096`, `#1105`, `#1107`, `#1114`, `#1115`, `#1116`, or dot's `#1109`/`#1112`/`#1113`/`#1117`.

## Grounding Anchors
- Frozen HEAD: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`effective-recipes.json` SHA-256: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`)
- Upstream packs referenced: `#1087`, `#1105`, `#1114`, `#1115`, `#1116`
- `formal296-formal-inclusion-catalog-patches.jsonl` SHA-256: `8aeac20daad64572f6984596bb5775ddf427755399afd78f4763a6e722313ae6`
- Counts: `296` slots / `63` distinct extensions (`83` NOTICE/SPDX slots, `4` `HOLD-OWN-01` Policy A gated slots).

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/formal296-formal-inclusion-catalog-patch-direct-input-v1/test_formal296_formal_inclusion_patches.py
```
