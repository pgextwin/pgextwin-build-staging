#!/usr/bin/env python3
"""Fail-closed local apply-input renderer for wrappers Owner Decision 1A (auth0_fdw standalone, PG15-18).

No network access, dispatch, signing, approval, or formal inclusion.
Without verified THIRD_PARTY_NOTICES original bytes and all four exact 1A PG bindings, no bundle candidate is emitted.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

SPEC_PATH = Path(__file__).with_name("apply-input-1a.json")


def render_deterministic_notice(about_data):
    """Canonical LF/UTF-8 notice; tie-break duplicate license text by the projected crate list."""
    projected = []
    for lic in about_data["licenses"]:
        crates = tuple(sorted(
            {(u["crate"]["name"], u["crate"]["version"]) for u in lic["used_by"]}
        ))
        # Normalize before sorting, not after. Both key and rendered text use
        # the same LF representation; host-specific crate metadata is omitted.
        text = lic["text"].replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
        projected.append((lic["id"], text, len(crates), crates))
    blocks = []
    for ident, text, _, crates in sorted(projected):
        used_str = json.dumps(
            [{"name": n, "version": v} for n, v in crates],
            separators=(",", ":"),
            ensure_ascii=False,
        )
        blocks.append(f"{ident} {used_str}\n{text}\n")
    return ("\n".join(blocks)).encode("utf-8")

def load_spec():
    return json.loads(SPEC_PATH.read_text(encoding="utf-8"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pg", type=int, help="Target PG major within 1A scope (15, 16, 17, or 18)")
    p.add_argument("--original", type=Path, help="Local THIRD_PARTY_NOTICES original file")
    p.add_argument("--binding", type=Path, action="append", default=[],
                   help="Repeat once per PG15-18; every binding must match the supplied original")
    p.add_argument("--output-dir", type=Path, help="Optional new local directory to materialize verified 1A inputs")
    args = p.parse_args(argv)

    spec = load_spec()
    premise = spec["decisionPremise"]
    src = spec["source"]
    notice_cfg = spec["noticeGenerationAndSupply"]
    allowed_majors = set(premise["pgMajors"])

    if bool(args.original) != bool(args.binding):
        p.error("--original and all four --binding files must be supplied together")
    if args.output_dir and not args.original:
        p.error("--output-dir requires verified --original and --binding (fail-closed)")
    if args.pg is not None and args.pg not in allowed_majors:
        p.error("pgMajor outside 1A scope (PG15-18 only; PG19 is experimental and excluded)")

    out = {
        "candidateOnly": True,
        "productAcceptance": False,
        "formalInclusion": False,
        "formalRedistribution": False,
        "decisionPremise": premise["option"],
        "ownerApprovalRequired": True,
        "ownerSelectionConfirmed": False,
        "pgMajor": args.pg,
        "enabledFdws": premise["enabledFdws"],
        "bundleCandidateEmitted": False,
        "originalIdentityCompared": False,
        "verifiedBindingPgMajors": [],
        "candidateLicenseFile": None,
        "candidateZipRow": None,
        "candidateExtensionJson": None,
        "noticeGenerationAndSupply": {
            "failClosedWithoutOriginal": True,
            "expectedNoticeSha256FromHistoricalReceipts": False,
            "generatedPath": notice_cfg["generatedPath"],
            "repositoryPath": notice_cfg["repositoryPath"],
            "zipDestination": notice_cfg["zipDestination"],
            "generationSteps": notice_cfg["generationSteps"],
        },
        "postShaMatchSteps": spec["postShaMatchSteps"],
    }

    if args.original is None:
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0

    if args.pg is None:
        p.error("--pg is required when supplying --original and --binding")
    if args.original.is_symlink() or not args.original.is_file():
        p.error("supplied --original must be an ordinary local file")
    if len(args.binding) != len(allowed_majors):
        p.error("complete one-binding-per-PG15-18 set required for the common NOTICE candidate")

    expected_scope = {
        "decisionPremise": "1A",
        "sourceCommit": src["commit"],
        "lockSha256": src["lockSha256"],
        "target": premise["target"],
        "enabledFdws": premise["enabledFdws"],
    }
    data = args.original.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if not data:
        p.error("empty original")
    seen = set()
    for path in args.binding:
        if path.is_symlink() or not path.is_file():
            p.error("each --binding must be an ordinary local file")
        binding = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(binding, dict) or any(binding.get(k) != v for k, v in expected_scope.items()):
            p.error("binding does not match 1A premise/source/lock/target/enabledFdws")
        pg = binding.get("pgMajor")
        if type(pg) is not int or pg not in allowed_majors or pg in seen:
            p.error("duplicate, invalid or out-of-scope PG binding")
        if not re.fullmatch(r"[0-9a-f]{64}", str(binding.get("sha256", ""))) or digest != binding["sha256"]:
            p.error("sha256 mismatch with binding")
        seen.add(pg)
    if seen != allowed_majors:
        p.error("PG15-18 binding set incomplete")

    cand_lic = {
        "origin": "build",
        "repositoryPath": notice_cfg["repositoryPath"],
        "generatedSource": "buildOutput",
        "generatedPath": notice_cfg["generatedPath"],
        "sha256": digest,
    }
    cand_zip = {
        "source": "license",
        "path": notice_cfg["repositoryPath"],
        "destination": notice_cfg["zipDestination"],
        "targets": ["zip"],
    }
    ext_cand = copy.deepcopy(spec["extensionBase1A"])
    ext_cand["license"]["files"].append(cand_lic)
    ext_cand["packaging"]["files"].append(cand_zip)
    ext_cand["aggregateNoticeOriginalSupplied"] = True
    ext_cand["packaging"]["packageInfo"] = [
        "aggregateNoticeOriginalSupplied=true" if row == "aggregateNoticeOriginalSupplied=false" else row
        for row in ext_cand["packaging"]["packageInfo"]
    ]
    ext_cand["decisionPremise"] = "1A"
    ext_cand["ownerSelectionConfirmed"] = False

    out.update(
        bundleCandidateEmitted=True,
        originalIdentityCompared=True,
        verifiedBindingPgMajors=sorted(seen),
        noticeBytes=len(data),
        noticeSha256=digest,
        candidateLicenseFile=cand_lic,
        candidateZipRow=cand_zip,
        candidateExtensionJson=ext_cand,
    )

    if args.output_dir is not None:
        if args.output_dir.exists():
            p.error("--output-dir must not already exist")
        args.output_dir.mkdir(parents=False, exist_ok=False)
        notice_out = args.output_dir / notice_cfg["repositoryPath"]
        notice_out.parent.mkdir(parents=True, exist_ok=True)
        notice_out.write_bytes(data)
        (args.output_dir / "extension.1a.candidate.json").write_text(
            json.dumps(ext_cand, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        (args.output_dir / "apply-result.json").write_text(
            json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
        )

    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
