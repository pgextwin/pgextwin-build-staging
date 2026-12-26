#!/usr/bin/env python3
"""Exercise the actual new candidate/CLI preview against the #927 split."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import prepare_not_included_preview as preview
import prepare_not_included_split as split
from test_not_included_split import Groups, check_readme


class CentralIndex(HTMLParser):
    def __init__(self, lang):
        super().__init__(convert_charrefs=True)
        self.lang = lang
        self.cards = []
        self.in_filter = False
        self.filter_text = []
        self.private = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "li" and "data-scope" in a:
            self.cards.append((a["data-name"], json.loads(a["data-scope"])))
        elif tag == "script" and a.get("id") == "filters-" + self.lang:
            self.in_filter = True
        elif tag == "meta" and a.get("name") == "robots" and a.get("content") == "noindex,nofollow":
            self.private = True

    def handle_data(self, s):
        if self.in_filter:
            self.filter_text.append(s)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_filter = False


def check_page(path, lang, rows, watch_tier, keys):
    html = path.read_text(encoding="utf-8")
    idx = CentralIndex(lang)
    idx.feed(html)
    names = {name for name, _ in keys}
    excluded = {r["id"] for r in rows}
    assert idx.private and len(idx.cards) == 63
    assert {(name, int(x["pg"])) for name, scopes in idx.cards for x in scopes} == keys
    assert sum(len(scopes) for _, scopes in idx.cards) == 296
    assert set(json.loads("".join(idx.filter_text))) == names
    assert not excluded & names
    groups = Groups()
    groups.feed(html)
    assert list(groups.groups) == [split.NON_INCLUDED_GROUP_ID, split.WATCH_ID]
    nc, watch = groups.groups[split.NON_INCLUDED_GROUP_ID], groups.groups[split.WATCH_ID]
    assert [x["id"] for x in nc] == [x["id"] for x in rows] and len(nc) == 29
    assert [x["id"] for x in watch] == [x["id"] for x in watch_tier["items"]] and len(watch) == 5
    for got, want in zip(nc, rows):
        assert got["hrefs"] == [want["officialUrl"]]
        assert got["cells"] == [want["displayName"][lang], preview.OFFICIAL_LABEL[lang], preview.reviewed_reason(want, lang)]
    for got, want in zip(watch, watch_tier["items"]):
        rel = "extensions/" + want["id"] + ".html"
        assert got["hrefs"] == [rel, want["officialUrl"]] and (path.parent / rel).is_file()
        assert got["cells"][0].startswith(want["displayName"][lang])
        assert got["cells"][1:] == [want["officialLabel"][lang], want["reason"][lang]]
    assert {x.stem for x in (path.parent / "extensions").glob("*.html")} == names


def main():
    p = argparse.ArgumentParser()
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "ui", "old-catalog"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    paths = [a.central_ledger, a.projection, a.renderer, a.ui] + [a.old_catalog / n for n in split.LEGACY_PINS]
    paths += [a.candidate_repo / n for n in (
        "registry/private/central-candidates.json", "registry/private/central-candidates.sha256",
        "registry/private/compatibility-input.json", "registry/private/current-six-scope.json",
        "tools/registry-v1/staging_preview.py", "tools/registry-v1/compile_feed.py",
        "tools/registry-v1/parity_preview.py", "dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj",
        "site/ja/index.html", "site/en/index.html", "site/assets/parity-filter.js",
    )]
    before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths]
    with tempfile.TemporaryDirectory(prefix="direct-candidate-preview-") as td:
        dest = Path(td) / "joined.PRIVATE"
        cmd = [sys.executable, str(Path(__file__).with_name("prepare_not_included_candidate.py")), "--out", str(dest)]
        for name in ("candidate-repo", "central-ledger", "projection", "renderer", "ui", "old-catalog"):
            cmd += ["--" + name, str(getattr(a, name.replace("-", "_")).resolve())]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
        assert json.loads(proc.stdout) == {"candidatePackages": 63, "candidateSlots": 296, "canonicalNonIncluded": 29,
            "separateWatchNotes": 5, "candidateOverlap": 0, "privateFeedRejected": True, "formalBindingCount": 0,
            "releaseEligible": False, "productionSwitch": False}
        print("PASS 1/6 actual new candidate validation, 296 exact central slots, private CLI compiler refusal")
        rows = preview.load_projection(a.projection)
        data = split.make_split_view(a.projection, a.renderer, a.old_catalog)
        ledger = json.loads(a.central_ledger.read_bytes())
        keys = {(x["name"], x["pgMajor"]) for x in ledger["targets"]}
        assert len(keys) == 296 and not {x["id"] for x in rows} & {x[0] for x in keys}
        print("PASS 2/6 canonical 29 excluded from actual central candidate selection")
        for i, lang in enumerate(preview.LANGS, 3):
            root = dest / "catalog" / lang
            check_page(root / "index.html", lang, rows, data["watch_tier"], keys)
            check_readme((root / "non-included.README-preview.md").read_text(encoding="utf-8"), data, lang)
            print(f"PASS {i}/6 {lang} real private candidate index: 63/296; separate 29+5, filters/details/README parity")
        assert not any(path.name in {"current.json", "feed.json", "not-included.json"} for path in dest.rglob("*"))
        print("PASS 5/6 no generated feed or production v1 config")
    assert [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths] == before
    print("PASS 6/6 all candidate/ledger/old-catalog inputs unchanged; private temporary output only")


if __name__ == "__main__":
    main()
