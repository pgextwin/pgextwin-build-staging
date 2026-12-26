#!/usr/bin/env python3
"""Actual two-surface offline test: no updates to the catalog, old validator or site."""
from __future__ import annotations
import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys

import prepare_not_included_preview as preview
import prepare_not_included_split as split


class Groups(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.group = None
        self.groups = {}
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "details" and "data-not-included-tier" in a:
            self.group = a["data-not-included-tier"]
            self.groups[self.group] = []
        elif tag == "tr" and "data-not-included-id" in a:
            self.row = {"id": a["data-not-included-id"], "cells": [], "hrefs": []}
        elif self.row is not None and tag in ("th", "td"):
            self.cell = []
        elif self.row is not None and tag == "a":
            self.row["hrefs"].append(a["href"])

    def handle_data(self, s):
        if self.cell is not None:
            self.cell.append(s)

    def handle_endtag(self, tag):
        if self.row is not None and tag in ("th", "td"):
            self.row["cells"].append("".join(self.cell))
            self.cell = None
        elif self.row is not None and tag == "tr":
            self.groups[self.group].append(self.row)
            self.row = None
        elif tag == "details":
            self.group = None


def check_html(body, data, lang):
    parser = Groups()
    parser.feed(body)
    assert list(parser.groups) == [split.NON_INCLUDED_GROUP_ID, split.WATCH_ID]
    nc = parser.groups[split.NON_INCLUDED_GROUP_ID]
    watch = parser.groups[split.WATCH_ID]
    expected_nc = data["canonical_rows"]
    expected_watch = data["watch_tier"]["items"]
    assert len(nc) == 29 and len(watch) == 5
    assert [x["id"] for x in nc] == [x["id"] for x in expected_nc]
    assert [x["id"] for x in watch] == [x["id"] for x in expected_watch]
    for got, expected in zip(nc, expected_nc):
        assert got["hrefs"] == [expected["officialUrl"]]
        assert got["cells"] == [expected["displayName"][lang], preview.OFFICIAL_LABEL[lang], preview.reviewed_reason(expected, lang)]
    for got, expected in zip(watch, expected_watch):
        assert got["hrefs"] == ["#extension-" + expected["id"], expected["officialUrl"]]
        assert got["cells"][0].startswith(expected["displayName"][lang])
        assert got["cells"][1:] == [expected["officialLabel"][lang], expected["reason"][lang]]
    assert not {x["id"] for x in nc} & {x["id"] for x in watch}


def check_readme(body, data, lang):
    # Execute actual old render_readme_section, and inspect its distinct tables
    # rather than counting all rows as non-included.
    nc, watch = data["view"]["tiers"]
    header_nc = "### " + nc["heading"][lang]
    header_watch = "### " + watch["heading"][lang]
    first, second = body.split(header_watch, 1)
    assert header_nc in first and header_nc not in second
    escape = data["sync"]["_md_escape"]
    for block, tier, expected_count in ((first, nc, 29), (second, watch, 5)):
        rendered_rows = [x for x in block.splitlines() if x.startswith("| ")][2:]
        assert len(rendered_rows) == expected_count
        expected = [
            f"| {escape(x['displayName'][lang])} | [{escape(x['officialLabel'][lang])}]({x['officialUrl']}) | {escape(x['reason'][lang])} |"
            for x in tier["items"]
        ]
        assert rendered_rows == expected


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--projection", required=True, type=Path)
    p.add_argument("--renderer", required=True, type=Path)
    p.add_argument("--ui", required=True, type=Path)
    p.add_argument("--catalog-root", required=True, type=Path)
    a = p.parse_args()
    paths = [a.projection, a.renderer, a.ui] + [a.catalog_root / name for name in split.LEGACY_PINS]
    before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths]
    assert before == [preview.PROJECTION_SHA256, preview.RENDERER_SHA256, preview.UI_SHA256, *split.LEGACY_PINS.values()]
    print("PASS 1/9 exact retained input byte pins (9/9)")
    data = split.make_split_view(a.projection, a.renderer, a.catalog_root)
    assert data["renderer"]["validate_not_included_config"](data["legacy"]) == data["legacy"]
    assert data["sync"]["validate_against_catalog"](a.catalog_root, data["legacy"]) == []
    print("PASS 2/9 unchanged legacy v1/official-watch catalog validation")
    assert len(data["canonical_ids"]) == 29 and len(data["watch_ids"]) == 5
    assert not data["canonical_ids"] & data["watch_ids"]
    assert data["view"]["tiers"][1] == data["watch_tier"]
    print("PASS 3/9 canonical count 29/29; distinct validated watch routes 5/5, overlap 0")
    n = 3
    for lang in preview.LANGS:
        for mode in ("html", "readme"):
            output = split.render_split(a.projection, a.renderer, a.ui, a.catalog_root, lang, mode)
            if mode == "html":
                check_html(output, data, lang)
            else:
                check_readme(output, data, lang)
            proc = subprocess.run([
                sys.executable, str(Path(split.__file__)), "--projection", str(a.projection),
                "--renderer", str(a.renderer), "--ui", str(a.ui), "--catalog-root", str(a.catalog_root),
                "--lang", lang, "--format", mode,
            ], text=True, capture_output=True, check=True)
            assert proc.stdout == output + "\n"
            n += 1
            print(f"PASS {n}/9 {lang} {mode}: exact 29 canonical + separate 5 watch rows and CLI readback")
    try:
        data["renderer"]["validate_not_included_config"](data["view"])
    except ValueError as e:
        assert "must contain tiers" in str(e)
    else:
        raise AssertionError("Production v1 validator must continue rejecting this presentation view")
    print("PASS 8/9 production HOLD retained; no v1 validation bypass")
    assert [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths] == before
    print("PASS 9/9 all original inputs byte-unchanged; stdout only")


if __name__ == "__main__":
    main()
