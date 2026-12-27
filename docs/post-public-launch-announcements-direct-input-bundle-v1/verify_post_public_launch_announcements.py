#!/usr/bin/env python3
"""Offline verifier for post-public launch announcements direct-input bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "post-public-launch-announcements-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
FENCE_RE = re.compile(r"```text\n(.*?)\n```", re.DOTALL)
MAILTO_RE = re.compile(r"mailto:", re.IGNORECASE)

EXPECTED_CHANNEL_IDS = [
    "GITHUB_RELEASE_DISCUSSIONS",
    "X_SHORT_AND_THREAD",
    "WEBSITE_NEWS",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_bundle(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []

    if manifest.get("schema") != "pgextwin.post_public_launch_announcements_direct_input_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    num = manifest.get("numerator", {})
    if num.get("postPublicLaunchAnnouncementsDirectInput", {}).get("after") != 1:
        errors.append("postPublicLaunchAnnouncementsDirectInput.after must be 1")
    if num.get("actualLaunchAnnouncementPosted", {}).get("actual") != 0:
        errors.append("actualLaunchAnnouncementPosted.actual must stay 0")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")

    channels = manifest.get("channels", [])
    if len(channels) != 3:
        errors.append(f"expected 3 channels, got {len(channels)}")
    cids = [c.get("channelId") for c in channels]
    if cids != EXPECTED_CHANNEL_IDS or len(set(cids)) != 3:
        errors.append(f"channelIds mismatch: {cids}")

    ledger = manifest.get("nullTokensPreservation", {}).get("ledger", {})
    if not isinstance(ledger, dict) or len(ledger) != 10:
        errors.append(f"expected 10 preserved null tokens in ledger, got {len(ledger) if isinstance(ledger, dict) else 'n/a'}")
    else:
        for tok, entry in ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"token {tok} must be null / UNINJECTED_NULL")

    observed_tokens: set[str] = set()
    for ch in channels:
        cid = ch["channelId"]
        fpath = bundle_dir / ch["file"]
        if not fpath.exists():
            errors.append(f"missing announcement file for {cid}: {fpath}")
            continue
        raw = fpath.read_bytes()
        if len(raw) != ch["bytes"]:
            errors.append(f"{cid}: bytes mismatch ({len(raw)} != {ch['bytes']})")
        if sha256_bytes(raw) != ch["sha256"]:
            errors.append(f"{cid}: sha256 mismatch")

        txt = raw.decode("utf-8")
        if MAILTO_RE.search(txt):
            errors.append(f"{cid}: forbidden mailto: found")
        if "## English" not in txt or "## 日本語" not in txt:
            errors.append(f"{cid}: missing EN or JA section")
        for fact in ("63", "296", "29"):
            if fact not in txt:
                errors.append(f"{cid}: missing verified fact {fact}")

        toks = sorted(set(TOKEN_RE.findall(txt)))
        if toks != sorted(ch.get("tokensUsed", [])):
            errors.append(f"{cid}: tokensUsed mismatch ({toks} != {ch.get('tokensUsed')})")
        observed_tokens.update(toks)
        for tok in toks:
            if tok not in ledger:
                errors.append(f"{cid}: unregistered token {tok}")

        if cid == "X_SHORT_AND_THREAD":
            blocks = FENCE_RE.findall(txt)
            if len(blocks) != 8:
                errors.append(f"X_SHORT_AND_THREAD expected 8 text blocks, got {len(blocks)}")
            for idx, blk in enumerate(blocks, 1):
                if len(blk.strip()) > 280:
                    errors.append(f"X block #{idx} exceeds 280 chars ({len(blk.strip())})")

    if sorted(observed_tokens) != sorted(manifest.get("nullTokensPreservation", {}).get("tokensUsedInTexts", [])):
        errors.append("observed tokens across texts do not match tokensUsedInTexts")

    gov = manifest.get("governance", {})
    for key, val in gov.items():
        if key.endswith(("Executed", "Posted")) and val is not False:
            errors.append(f"governance.{key} must be False, got {val}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    errors = verify_bundle(manifest, args.manifest.resolve().parent)
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: post-public launch announcements bundle (3 channels x EN/JA, 10 null tokens) succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
