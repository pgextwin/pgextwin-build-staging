# `HOLD-IMPL-03` Sole Bounded Readback & Separate Package Artifact Wiring (`v1`)

## Purpose
Closes the remaining archive-layout implementation gap in **`HOLD-IMPL-03`** identified in `#873` and `#876` on top of the `#842` ← `#847` ← `#850` stack (`rehearsal/producer-observed-preflight-wire-v1`, HEAD `c1152e0ec4f7898722c7ef5964b8ab6a710a45ea`):
- Unchanged reviewers `#622` (`review-final-private-build-output.py`) and `#662` (`review-dependency-bridge-batch.py`) require an outer artifact ZIP whose **sole member** is `["readback.json"]` (`SOLE_BOUNDED_READBACK_REQUIRED` / `CONNECTED_SOLE_REVIEWED_READBACK`), with the unsigned package ZIP supplied separately without repacking.
- Previously, `.github/workflows/central-extension-attested.yml` and `.github/workflows/record16-extension-attested.yml` uploaded both `readback.json` and `unsigned-inner.zip` together in one combined artifact (`single-slot-final-<run_id>-a<attempt>`).

## Changes
In both `.github/workflows/central-extension-attested.yml` and `.github/workflows/record16-extension-attested.yml` (preserving the existing combined artifact for backward compatibility):
1. Added a dedicated **sole bounded readback** upload step (`single-slot-final-readback-${{ github.run_id }}-a${{ github.run_attempt }}`) uploading only `readback.json` (`if-no-files-found: error`, `retention-days: 3`, pinned `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`).
2. Added a dedicated **separate unsigned package** upload step (`single-slot-final-package-${{ github.run_id }}-a${{ github.run_attempt }}`) uploading only `unsigned-inner.zip` (`if-no-files-found: ignore`, `retention-days: 3`, same pinned action SHA).
3. Added offline verification `scripts/final-private-prep/test-sole-bounded-readback-artifact-wire.py`.

## Boundaries
- No validator or reviewer changes (`#622`/`#662` remain unchanged).
- No ZIP repacking, no `workflow_dispatch`, no formal binding (`formalBindingCount=0`), no signing, no publication, no merge.
- Staging-PR implementation readiness for `HOLD-IMPL-03` (`#842` + `#847` + `#850` + sole-readback separation) is now complete; live candidate integration and `HOLD-LIVE-01` dispatch remain separate.
