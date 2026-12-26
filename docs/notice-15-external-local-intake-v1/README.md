# Remaining fifteen NOTICE BUILD_COMPARE slots — exact local external inputs

Draft over #817 exact head `f1d828e42527bd2573c08cb72dfe4f89cbc3c4e9`.
15 reviewed slots only: `orafce|15..19` → `pg_stat_monitor|15..19` → `h3|15..19`.
The current 46-slot clean wave is independent; do not change its active private
candidate HEAD. No additional priority/NOTICE denominator, no dispatch, merge,
public release, signing or formal binding. Actual results remain unobserved here.

## Same-Run local intake

* orafce 4.17.3 and pg_stat_monitor 2.4.1: same already pinned Git commit
  and same SDK as #817. Their previous adapters used online pip. The private
  diagnostic driver now requires the explicit per-slot
  `allow_pinned_meson_ninja_get=true` and exact `meson_ninja_pins` from this
  locked input list. Host intake downloads only the two exact pinned wheel URLs,
  size/SHA verifies both, passes their owned root explicitly to the adapter.
  Diagnostic adapter uses fresh venv and local `pip --isolated --no-index
  --no-deps --no-cache-dir`; Meson `--wrap-mode=nodownload`. No online pip
  on the private diagnostic route. The existing ordinary route is untouched.
* h3-pg 4.2.3: same fixed upstream commit
  `04227cb62a7338eb2a655fff875b125de2f043f4`. Reviewed upstream
  `cmake/h3/CMakeLists.txt` uses h3 core v4.2.0, original archive URL
  `https://github.com/uber/h3/archive/refs/tags/v4.2.0.tar.gz`, SHA-256 `438db46fc2b388785d2a0d8e26aa5509739240a7b50b2510c416778d871a4e11`.
  The explicitly approved direct canonical acquisition URL is
  `https://codeload.github.com/uber/h3/tar.gz/refs/tags/v4.2.0` only; no redirects, fallback, credentials
  or other GET. The compressed original's byte count has not been observed here:
  stream bounded, compare exact SHA-256, measure actual size in the Run.
  Extract only owned regular members; three known fixed website symlinks
  (`community`, `comparisons`, `highlights`) are not materialized; upstream
  ENABLE_DOCS=OFF remains unchanged. Actual core LICENSE must equal the pinned
  packaged notice. The driver passes the validated local source to CMake with
  `FETCHCONTENT_SOURCE_DIR_H3` and `FETCHCONTENT_FULLY_DISCONNECTED=ON`;
  no CMake FetchContent network retrieval. The existing normal adapter route
  without this private-owned input remains unchanged.

The raw external original(s) are rehashed and deleted after use before any
successful diagnostic pair is emitted. Other owned content is removed by the
existing outer cleanup. Failure returns only bounded readback; no raw inputs.
No SDK/core/compile flags/license conditions relaxed. These are source/build
diagnostics, not runtime or production NOTICE/SBOM provenance.

## Muse adoption

Apply only this stacked delta to the end of the current private NOTICE clean
wave; do not overwrite other lanes. Candidate effective-recipe common input
roster must include the new helper and fixture test per existing policy and
recompute all 296 hashes and the three exact adapter input hashes. Verify blob
readback. The shared diagnostic driver pin in the Q3C candidate roster is
updated; regenerate the genuine Q3C lock only if Q3C is actually run again.
If #820 is also applied later, its independent roaring runtime entry overlaps
`single-slot-final.py`; retain both the #817/#this ordinary build and #820
runtime branches. Do not apply a stale full-file replacement. Main registration
input schema is unchanged.

For each of the 15 literal slots (see [direct input rows](dispatch-params-15.json)):
```sh
python scripts/final-private-prep/notice-61-inputs.py source-reference --slot 'orafce|15' --out source.json
python scripts/final-private-prep/prepare-seq1-dispatch.py frame --slot 'orafce|15' --expected-commit "$NEW_HEAD" --live-preflight fresh-live.json --source-reference source.json --sdk-receipt sdk-15.json --isolation-receipt pgport-readback.json --out frame
# Issue new genuine owner approval outside candidate HEAD: exact row + actual frame SHA,
# repository_id, workflow_head/ref, actual epoch (<=900s), attempt=1, approved=true.
# Do not reuse another slot approval or any stale #817 recipe/hash.
python scripts/final-private-prep/prepare-seq1-dispatch.py pack --slot 'orafce|15' --expected-commit "$NEW_HEAD" --inputs frame --approval genuine.json --output dispatch.json
# Muse only; no dispatch in this change
gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < dispatch.json
```

One slot at a time, no overlapping Run. Expected actual receipt
`actualNotice61DiagnosticObservation.status=MATCH_NOTICE_61_DECLARED_NOTICE_MEMBERS_DIAGNOSTIC_ONLY`,
`actualNotice61ExternalInputs.originalsDeleted=true`,
`rawOriginalsUploaded=false`, `workspaceRemoved=true`,
`formalBindingCount=0`; keep exact `unsigned-inner.zip` + `readback.json`.
Supply actual artifact identity/CRC/SHAs to NOTICE compare; no actual result is
inferred here. Ordinary final ZIP, new SPDX and separate producer join remain
separate from diagnostic member evidence.
