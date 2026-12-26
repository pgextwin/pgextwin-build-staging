#!/usr/bin/env python3
"""Join #927's split preview to the actual retained new private catalog candidate.

Produces a fresh private LOCAL preview only. No feed, adoption, publication or
changes to the candidate checkout, old catalog, or existing data.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import prepare_not_included_preview as preview
import prepare_not_included_split as split


def bind_candidate(repo: Path, ledger_path: Path) -> dict:
    # Import the caller's already reviewed local candidate modules, not a copy.
    sys.dont_write_bytecode = True
    module_dir = repo.resolve() / "tools/registry-v1"
    sys.path.insert(0, str(module_dir))
    try:
        staging = importlib.import_module("staging_preview")
        compiler = importlib.import_module("compile_feed")
    finally:
        sys.path.pop(0)
    for mod, filename in [(staging, "staging_preview.py"), (compiler, "compile_feed.py")]:
        if Path(mod.__file__).resolve() != (module_dir / filename).resolve():
            raise ValueError("Unexpected retained catalog module")
    registry = staging.validate()
    raw = ledger_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != registry["sourceMatrixSHA256"]:
        raise ValueError("Candidate registry source matrix differs from original ledger")
    ledger = json.loads(raw)
    candidate = {(p["id"], t["pgMajor"]): t for p in registry["packages"] for t in p["targets"]}
    source = {(t["name"], t["pgMajor"]): t for t in ledger["targets"]}
    names = {name for name, _ in candidate}
    fields = ("pgMajor", "postgresqlVersion", "source", "sourceHost", "upstreamCommit", "upstreamRef", "upstreamVersion", "recipeKind")
    if len(names) != 63 or len(candidate) != 296 or len(source) != len(ledger["targets"]) or candidate.keys() != source.keys():
        raise ValueError("Central slot roster differs")
    if any(candidate[key][f] != source[key][f] for key in candidate for f in fields):
        raise ValueError("Candidate and original central fields differ")
    if registry["releaseEligible"] is not False or any(t["assetSHA256"] is not None for t in candidate.values()):
        raise ValueError("Expected unbound private candidate")
    # Actual existing local CLI profile identities are used solely to exercise
    # the unchanged compiler rejection of this unbound input. No new IDs/feeds.
    csproj = ET.parse(repo / "dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj")
    cid = int(csproj.findtext(".//CatalogRepositoryId"))
    bid = int(csproj.findtext(".//BuildRepositoryId"))
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    try:
        compiler.compile_feed(registry, catalog_commit=commit, catalog_repository_id=cid, build_repository_id=bid)
    except compiler.InvalidRegistry:
        pass
    else:
        raise ValueError("Unbound registry unexpectedly produced a feed")
    return {"staging": staging, "registry": registry, "names": names, "slots": set(candidate)}


def compose(out: Path, repo: Path, ledger: Path, projection: Path,
            renderer: Path, ui_file: Path, old_catalog: Path) -> dict:
    repo, old_catalog, out = repo.resolve(), old_catalog.resolve(), out.resolve()
    if not out.name.endswith(".PRIVATE") or out.exists() or not out.parent.is_dir():
        raise ValueError("Specify fresh private output ending in .PRIVATE")
    if out.is_relative_to(repo) or out.is_relative_to(old_catalog):
        raise ValueError("Never write inside a source checkout")
    candidate = bind_candidate(repo, ledger)
    separate = split.make_split_view(projection, renderer, old_catalog)
    if candidate["names"] & separate["canonical_ids"] or not separate["watch_ids"] <= candidate["names"]:
        raise ValueError("Non-included/candidate selection or separate-watch ownership mismatch")
    ui = json.loads(preview.read_pinned(ui_file, preview.UI_SHA256))
    # Execute the actual new-candidate renderer in a fresh private temporary
    # directory, keeping its existing central filter and detail projections.
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".private-display-") as td:
        target = Path(td) / "candidate"
        target.mkdir()
        candidate["staging"].render(candidate["registry"], target, None, None)
        for lang in preview.LANGS:
            index = target / "catalog" / lang / "index.html"
            base = index.read_text(encoding="utf-8")
            if base.count("</main>") != 1 or "noindex,nofollow" not in base:
                raise ValueError("Expected private candidate page")
            ui[lang]["notIncludedSelfBuiltLink"] = "pgextwin 候補詳細" if lang == "ja" else "pgextwin candidate details"
            panel = separate["renderer"]["render_not_included_section"](
                separate["view"], lang, ui, distributed_names=candidate["names"]
            )
            # The legacy route notes link to index anchors. Use only the actual
            # generated detail pages in the new candidate, not download claims.
            for name in sorted(separate["watch_ids"]):
                detail = index.parent / "extensions" / (name + ".html")
                old = 'href="#extension-' + html.escape(name, quote=True) + '"'
                new = 'href="extensions/' + html.escape(name, quote=True) + '.html"'
                if not detail.is_file() or panel.count(old) != 1:
                    raise ValueError("Candidate detail link missing")
                panel = panel.replace(old, new, 1)
            section = '<section id="private-candidate-non-included-preview">' + panel + '</section>'
            index.write_text(base.replace("</main>", section + "</main>", 1), encoding="utf-8")
            (index.parent / "non-included.README-preview.md").write_text(
                separate["sync"]["render_readme_section"](separate["view"], lang), encoding="utf-8")
        if out.exists():
            raise ValueError("Private output appeared during generation")
        os.rename(target, out)
    return {"candidatePackages": len(candidate["names"]), "candidateSlots": len(candidate["slots"]),
            "canonicalNonIncluded": len(separate["canonical_ids"]), "separateWatchNotes": len(separate["watch_ids"]),
            "candidateOverlap": 0, "privateFeedRejected": True, "formalBindingCount": 0,
            "releaseEligible": False, "productionSwitch": False}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("out", "candidate-repo", "central-ledger", "projection", "renderer", "ui", "old-catalog"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    result = compose(a.out, a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.ui, a.old_catalog)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
