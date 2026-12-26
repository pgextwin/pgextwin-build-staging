#!/usr/bin/env python3
"""Offline proof against the actual unchanged catalog renderer and #907 projection."""
import argparse
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys

import prepare_not_included_preview as adapter


class RowReader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None
        self.link_count = 0
        self.groups = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "details" and "data-not-included-tier" in d:
            self.groups.append(d["data-not-included-tier"])
        if tag == "tr" and "data-not-included-id" in d:
            self.row = {"id": d["data-not-included-id"], "cells": [], "hrefs": []}
        elif self.row is not None and tag in ("th", "td"):
            self.cell = []
        elif self.row is not None and tag == "a":
            self.row["hrefs"].append(d.get("href"))
            self.link_count += 1
            assert d.get("rel") == "noopener noreferrer"

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if self.row is not None and tag in ("th", "td"):
            self.row["cells"].append("".join(self.cell))
            self.cell = None
        elif self.row is not None and tag == "tr":
            self.rows.append(self.row)
            self.row = None


def test_render(html, rows, lang):
    parser = RowReader()
    parser.feed(html)
    assert parser.groups == ["canonical-non-included-preview"]
    assert parser.link_count == 29
    assert [row["id"] for row in parser.rows] == [row["id"] for row in rows]
    for got, expected in zip(parser.rows, rows):
        assert got["hrefs"] == [expected["officialUrl"]]
        assert got["cells"] == [
            expected["displayName"][lang],
            adapter.OFFICIAL_LABEL[lang],
            adapter.reviewed_reason(expected, lang),
        ]
    return len(parser.rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--projection", required=True, type=Path)
    p.add_argument("--renderer", required=True, type=Path)
    p.add_argument("--ui", required=True, type=Path)
    a = p.parse_args()
    paths = [a.projection, a.renderer, a.ui]
    before = [hashlib.sha256(x.read_bytes()).hexdigest() for x in paths]
    assert before == [adapter.PROJECTION_SHA256, adapter.RENDERER_SHA256, adapter.UI_SHA256]
    print("PASS 1/7 exact input pins")
    actual = adapter.load_actual_renderer(a.renderer)
    rows = adapter.load_projection(a.projection)
    original = json.dumps(rows, ensure_ascii=False, sort_keys=True)
    assert len(rows) == 29 and all(set(row) == adapter.FIELDS for row in rows)
    print("PASS 2/7 exact five-field projection 29/29")
    view = adapter.make_preview_view(rows, actual)
    assert json.dumps(rows, ensure_ascii=False, sort_keys=True) == original
    assert len(view["tiers"]) == 1 and view["tiers"][0]["id"] == "canonical-non-included-preview"
    print("PASS 3/7 neutral preview view; no source edits or invented classifications")
    for i, lang in enumerate(adapter.LANGS, 4):
        got = adapter.render_preview(a.projection, a.renderer, a.ui, lang)
        assert test_render(got, rows, lang) == 29
        # Exercise the actual CLI entry point as well as its pure function.
        command = [sys.executable, str(Path(adapter.__file__)), "--projection", str(a.projection),
                   "--renderer", str(a.renderer), "--ui", str(a.ui), "--lang", lang]
        proc = subprocess.run(command, check=True, text=True, capture_output=True)
        assert proc.stdout == got + "\n"
        assert "{count}" not in got
        print(f"PASS {i}/7 {lang}: 29/29 rows, official hrefs, historic dates, labels and reasons exact")
    try:
        actual["validate_not_included_config"](view)
    except ValueError as e:
        assert str(e) == "not-included.json must contain tiers ['cli-unsupported', 'official-not-adopted-self-built']"
    else:
        raise AssertionError("Legacy v1 validator did not reject the neutral preview")
    print("PASS 6/7 expected legacy v1 validator HOLD; no bypass or production acceptance")
    assert [hashlib.sha256(x.read_bytes()).hexdigest() for x in paths] == before
    print("PASS 7/7 all inputs byte-unchanged; no site/catalog writes")


if __name__ == "__main__":
    main()
