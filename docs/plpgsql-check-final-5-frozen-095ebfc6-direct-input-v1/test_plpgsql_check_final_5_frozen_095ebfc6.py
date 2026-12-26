#!/usr/bin/env python3
import json
import re
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "plpgsql-check-final-5-frozen-095ebfc6-slots.jsonl"
SUMMARY_PATH = PACK_DIR / "plpgsql-check-final-5-frozen-095ebfc6-summary.json"

FROZEN_HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
COMMON_SHA = "43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be"
INDEX_SHA = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"

FORBIDDEN_STRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
    "/tmp/",
    "/working_dir/",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def test_five_frozen_slots_and_summary():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in JSONL_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 5
    assert [r["pgMajor"] for r in rows] == [15, 16, 17, 18, 19]
    assert [r["ordinalIn296Plan"] for r in rows] == [247, 248, 249, 250, 251]
    assert summary["counts"]["frozenReadyDirectInputBefore"] == 0
    assert summary["counts"]["frozenReadyDirectInputAfter"] == 5
    assert summary["counts"]["frozenReadyDirectInputIncrement"] == 5
    assert summary["counts"]["formalPlpgsqlCheckCount"] == 0
    assert summary["counts"]["formalBindingCount"] == 0
    assert summary["targetFrozenCandidate"]["head"] == FROZEN_HEAD
    assert summary["targetFrozenCandidate"]["effectiveRecipesIndexSha256"] == INDEX_SHA
    assert summary["targetFrozenCandidate"]["commonCandidateFilesSha256"] == COMMON_SHA


def test_non_fabrication_and_frozen_pins():
    rows = [json.loads(line) for line in JSONL_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in rows:
        assert r["dispatchTarget"]["expected_commit"] == FROZEN_HEAD
        assert r["dispatchTarget"]["ref"] == "refs/heads/candidate/final-296-v1"
        assert r["frozenRecipeAndSourcePins"]["effectiveRecipesIndexSha256"] == INDEX_SHA
        assert r["frozenRecipeAndSourcePins"]["commonCandidateFilesSha256"] == COMMON_SHA
        assert r["frozenRecipeAndSourcePins"]["effectiveRecipeSha256"] != r["supersedesStaleReadyPr"]["staleEffectiveRecipeSha256"]
        assert r["expectedPostRunVerdict"]["commit"] == FROZEN_HEAD
        assert r["expectedPostRunVerdict"]["standardPackageInfoJsonRequiredFields"]["candidateHead"] == FROZEN_HEAD
        assert r["operatorSuppliedAtDispatch"]["fabricated"] is False
        assert r["operatorSuppliedAtDispatch"]["private_input_envelope"] is None
        assert r["operatorSuppliedAtDispatch"]["sdk_preflight"] is None
        assert r["formalBindingCount"] == 0
        assert r["formalPlpgsqlCheckCount"] == 0


def test_governance_and_hygiene():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    gov = summary["governance"]
    assert gov["draftOnly"] is True
    assert gov["formalCatalogInclusion"] is False
    assert gov["published"] is False
    assert gov["signed"] is False
    assert gov["merged"] is False
    assert gov["dispatched"] is False
    assert gov["upstreamSent"] is False
    assert gov["formalBindingCount"] == 0
    assert gov["formalPlpgsqlCheckCount"] == 0
    assert gov["noticeBoundReadyBatchRestarted"] is False

    for path in sorted(PACK_DIR.rglob("*")):
        if not path.is_file() or path.name == Path(__file__).name:
            continue
        text = path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_STRINGS:
            assert forbidden not in text, f"Forbidden string {forbidden!r} in {path}"
        emails = EMAIL_RE.findall(text)
        assert not emails, f"Unexpected email(s) {emails} in {path}"


def main():
    tests = [
        ("five_frozen_slots_and_summary", test_five_frozen_slots_and_summary),
        ("non_fabrication_and_frozen_pins", test_non_fabrication_and_frozen_pins),
        ("governance_and_hygiene", test_governance_and_hygiene),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")


if __name__ == "__main__":
    main()
