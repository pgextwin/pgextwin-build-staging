#!/usr/bin/env python3
"""Produce exact, reversible cutover REVIEW diffs, never an apply or publish command.

Reuse #927's validated split view and #928's actual private-candidate rendering.
Diff only public display fragments (not private central pages or ledgers).
"""
from __future__ import annotations
import argparse
import difflib
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import tempfile

import prepare_not_included_preview as preview
import prepare_not_included_split as split
import prepare_not_included_candidate as candidate

CATALOG_HEAD = "69cebbe314d2f0ae44406d215c6184c30ded020b"
READMES = {"en": "52b5aa0eb73058f62173be23df28d356509585d8",
           "ja": "cdaf0fea55b5f962588e2e1361896c1283bc2f2d"}
OPEN = '<section id="private-candidate-non-included-preview">'
CLOSE = "</section>"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(("blob " + str(len(raw)) + "\x00").encode() + raw).hexdigest()


class Rows(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.groups = {}
        self.tier = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "details" and "data-not-included-tier" in a:
            self.tier = a["data-not-included-tier"]
            need(self.tier not in self.groups, "duplicate tier")
            self.groups[self.tier] = []
        elif tag == "tr" and "data-not-included-id" in a:
            need(self.tier is not None, "row without tier")
            self.groups[self.tier].append(a["data-not-included-id"])

    def handle_endtag(self, tag):
        if tag == "details":
            self.tier = None


def exact_marked(text, begin, end):
    need(text.count(begin) == text.count(end) == 1, "source README marker inventory")
    a, b = text.index(begin), text.index(end) + len(end)
    need(a < b, "source README marker order")
    return text[a:b]


def exact_panel(text):
    need(text.count(OPEN) == 1, "candidate panel uniqueness")
    return text.split(OPEN, 1)[1].split(CLOSE, 1)[0]


def record_pair(out, key, old, new):
    old_bytes, new_bytes = old.encode(), new.encode()
    # Keep these as review-fragment paths only, not a production apply patch.
    a = old if old.endswith("\n") else old + "\n"
    b = new if new.endswith("\n") else new + "\n"
    diff = "".join(difflib.unified_diff(a.splitlines(keepends=True),
                                       b.splitlines(keepends=True),
                                       fromfile="old-reference/" + key,
                                       tofile="candidate-review/" + key))
    need(diff and old != new, "expected a real replacement delta")
    # Explicit forward/reverse exact-fragment replacement; no source file writes.
    carrier = "prefix\n" + old + "\nsuffix"
    need(carrier.count(old) == 1, "old preimage uniqueness")
    modified = carrier.replace(old, new, 1)
    need(modified == "prefix\n" + new + "\nsuffix"
         and modified.count(new) == 1 and modified.replace(new, old, 1) == carrier,
         "fragment forward/reverse roundtrip")
    path = out / (key + ".diff")
    path.write_text(diff, encoding="utf-8")
    return {"surface": key,
            "old": {"bytes": len(old_bytes), "sha256": sha(old_bytes)},
            "candidate": {"bytes": len(new_bytes), "sha256": sha(new_bytes)},
            "diff": {"file": path.name, "bytes": len(diff.encode()), "sha256": sha(diff.encode())},
            "reversibleExactFragment": True, "productionApply": False}


def make_review(out, repo, ledger, projection, renderer, ui_file, old_catalog, reads):
    out, repo, old_catalog = out.resolve(), repo.resolve(), old_catalog.resolve()
    need(out.name.endswith(".PRIVATE") and not out.exists() and out.parent.is_dir()
         and not out.is_relative_to(repo) and not out.is_relative_to(old_catalog),
         "fresh isolated review destination")
    separate = split.make_split_view(projection, renderer, old_catalog)
    canonical = separate["canonical_ids"]
    watch = separate["watch_ids"]
    legacy_cli = next(t for t in separate["legacy"]["tiers"] if t["id"] == "cli-unsupported")
    old_ids = {r["id"] for r in legacy_cli["items"]}
    need(len(canonical) == 29 and len(old_ids) == 8 and old_ids <= canonical
         and len(canonical - old_ids) == 21 and len(watch) == 5 and not watch & canonical,
         "actual current/canonical set partition")
    ui = json.loads(preview.read_pinned(ui_file, preview.UI_SHA256))
    out.mkdir(mode=0o700)
    surfaces = []
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".cutover-review-") as td:
        generated = Path(td) / "new-candidate.PRIVATE"
        result = candidate.compose(generated, repo, ledger, projection, renderer, ui_file, old_catalog)
        need(result["candidatePackages"] == 63 and result["candidateSlots"] == 296
             and result["canonicalNonIncluded"] == 29 and result["separateWatchNotes"] == 5
             and result["releaseEligible"] is False and result["productionSwitch"] is False,
             "existing candidate render evidence")
        for lang in preview.LANGS:
            raw_readme = reads[lang].read_bytes()
            need(blob(raw_readme) == READMES[lang], "exact tracked current README blob")
            old_panel = separate["renderer"]["render_not_included_section"](
                separate["legacy"], lang, ui, distributed_names=separate["distributed_names"])
            new_page = (generated / "catalog" / lang / "index.html").read_text(encoding="utf-8")
            need("noindex,nofollow" in new_page, "private preview only")
            new_panel = exact_panel(new_page)
            a, b = Rows(old_panel).groups, Rows(new_panel).groups
            need(set(a) == {"cli-unsupported", split.WATCH_ID}
                 and set(b) == {split.NON_INCLUDED_GROUP_ID, split.WATCH_ID}
                 and len(a["cli-unsupported"]) == 8 and set(a["cli-unsupported"]) == old_ids
                 and len(b[split.NON_INCLUDED_GROUP_ID]) == 29 and set(b[split.NON_INCLUDED_GROUP_ID]) == canonical
                 and len(a[split.WATCH_ID]) == len(b[split.WATCH_ID]) == 5
                 and set(a[split.WATCH_ID]) == set(b[split.WATCH_ID]) == watch,
                 "actual HTML row partition")
            surfaces.append(record_pair(out, lang + "-not-included-panel.html", old_panel, new_panel))
            old_block = exact_marked(raw_readme.decode(), separate["sync"]["BEGIN_MARKER"],
                                     separate["sync"]["END_MARKER"])
            need(old_block == separate["sync"]["render_readme_section"](separate["legacy"], lang),
                 "old exact tracked README vs unchanged sync render")
            new_block = (generated / "catalog" / lang / "non-included.README-preview.md").read_text(encoding="utf-8")
            need(new_block == separate["sync"]["render_readme_section"](separate["view"], lang),
                 "new exact candidate README vs unchanged sync render")
            surfaces.append(record_pair(out, lang + "-not-included-readme.md", old_block, new_block))
            print("PASS", lang, "actual old 8+5 to actual candidate preview 29+5, two exact reversible diffs")
    summary = {"schema": "pgextwin.non-included-prepublication-cutover-review/v1",
               "currentCatalogSourceHead": CATALOG_HEAD,
               "oldSourceTotalRows": 13, "oldCanonicalRows": 8, "candidateCanonicalRows": 29,
               "candidateNewCanonicalRows": 21, "separateWatchRowsPreserved": 5,
               "canonicalProjectionRows": 29, "candidateDisplayReviewSurfacesReady": len(surfaces),
               "candidateDisplayReviewSurfacesTotal": 4, "actualLiveDisplayChanged": False,
               "oldLegacyValidatorWeakened": False, "actualCandidateReleaseEligible": False,
               "formalBindingCount": 0, "surfaces": surfaces}
    (out / "review-manifest.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("out", "candidate-repo", "central-ledger", "projection", "renderer", "ui",
                "old-catalog", "old-readme-en", "old-readme-ja"):
        p.add_argument("--" + arg, type=Path, required=True)
    a = p.parse_args()
    result = make_review(a.out, a.candidate_repo, a.central_ledger, a.projection,
                         a.renderer, a.ui, a.old_catalog, {"en": a.old_readme_en, "ja": a.old_readme_ja})
    print(json.dumps({k: v for k, v in result.items() if k != "surfaces"}, sort_keys=True))


if __name__ == "__main__":
    main()
