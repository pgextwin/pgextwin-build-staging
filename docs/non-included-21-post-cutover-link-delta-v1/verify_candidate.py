#!/usr/bin/env python3
"""Verify the isolated c4a8e1d1 non-included hyperlink candidate; no network or deployment."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import subprocess
from html.parser import HTMLParser
from pathlib import Path

DIR = Path(__file__).resolve().parent
SPEC = json.loads((DIR / "execution-input.json").read_text(encoding="utf-8"))
FIELDS = ("id", "displayName", "reason", "lastReviewedOn", "officialUrl")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.pre = False
        self.body = []
        self.pre_links = []
        self.nav_links = []
        self.anchor = None
        self.feed(raw.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            assert not self.pre
            self.pre = True
        elif tag == "a":
            assert self.anchor is None
            self.anchor = [dict(attrs)["href"], "", self.pre]

    def handle_endtag(self, tag):
        if tag == "a":
            assert self.anchor is not None
            href, label, in_pre = self.anchor
            (self.pre_links if in_pre else self.nav_links).append((href, label))
            self.anchor = None
        elif tag == "pre":
            self.pre = False

    def handle_data(self, data):
        if self.pre:
            self.body.append(data)
        if self.anchor is not None:
            self.anchor[1] += data

    @property
    def text(self):
        return "".join(self.body)


def record_sha(item):
    return sha(json.dumps({k: item[k] for k in FIELDS}, sort_keys=True,
                          ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def row(text, item, lang):
    prefix = f'- {item["displayName"][lang]} ({item["id"]}) — '
    rows = [v for v in text.splitlines() if v.startswith(prefix)]
    assert len(rows) == 1, (item["id"], lang, "missing or duplicate row")
    value = rows[0]
    assert item["reason"][lang] in value
    date = item["lastReviewedOn"]
    marker = (f"(Last checked: {date})" if lang == "en"
              else f"（最終確認日: {date}）")
    assert marker in value
    assert value.endswith(f'<{item["officialUrl"]}>')
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True,
                        help="isolated checkout at exact base, with candidate.patch applied")
    args = parser.parse_args()
    root = args.root.resolve()
    base = SPEC["repository"]["baseHead"]
    assert git(root, "rev-parse", "HEAD").decode().strip() == base
    assert sha((DIR / "candidate.patch").read_bytes()) == SPEC["candidatePatch"]["sha256"]
    paths = git(root, "diff", "--name-only", base).decode().splitlines()
    assert sorted(paths) == sorted(v["path"] for v in SPEC["changedPaths"])
    for entry in SPEC["unchangedPaths"]:
        raw = (root / entry["path"]).read_bytes()
        assert sha(raw) == entry["sha256"]
        assert raw == git(root, "show", f"{base}:{entry['path']}")
    seed = json.loads((root / "site/data/not-included.json").read_bytes())["items"]
    assert len(seed) == 29 and len({x["id"] for x in seed}) == 29
    selected = {x["id"]: x["fiveFieldsSha256"] for x in SPEC["approved21"]}
    assert len(selected) == 21
    assert {x["id"] for x in seed} - set(selected) == set(SPEC["existing8Ids"])
    assert set(selected) <= {x["id"] for x in seed}
    for x in seed:
        if x["id"] in selected:
            assert record_sha(x) == selected[x["id"]]
    rows_checked = 0
    anchors_checked = 0
    for e in SPEC["changedPaths"]:
        path, lang = e["path"], e["language"]
        old = git(root, "show", f"{base}:{path}")
        new = (root / path).read_bytes()
        assert sha(old) == e["preSha256"] and sha(new) == e["postSha256"]
        assert len(old) == e["preBytes"] and len(new) == e["postBytes"]
        pre, post = Page(old), Page(new)
        assert pre.text == post.text, "existing visible text changed"
        assert pre.pre_links == [] and pre.nav_links == []
        assert post.nav_links == [(e["navHref"], e["navLabel"])]
        expected_links = []
        readme = (root / ("README.md" if lang == "en" else "README_ja.md")).read_text(encoding="utf-8")
        for x in seed:
            expected = row(readme, x, lang)
            assert row(pre.text, x, lang) == expected
            assert row(post.text, x, lang) == expected
            rows_checked += 2
            if x["id"] in selected:
                expected_links.append((x["officialUrl"], x["officialUrl"]))
        assert post.pre_links == expected_links
        anchors_checked += len(expected_links)

        # Reconstruct exactly the authorized #1621 nav and only 21 existing URL
        # text-to-anchor replacements. Every other byte must stay the same.
        lines = old.splitlines(keepends=True)
        header = lines[0]
        marker = b'<pre style="white-space:pre-wrap">'
        assert header.count(marker) == 1
        nav = (f'<nav aria-label="Language"><a href="{e["navHref"]}">'
               f'{e["navLabel"]}</a></nav>').encode("utf-8")
        lines[0] = header.replace(marker, nav + marker)
        modified = set()
        for i, line in enumerate(lines):
            plain = html.unescape(line.decode("utf-8"))
            for item in seed:
                if item["id"] not in selected:
                    continue
                prefix = f'- {item["displayName"][lang]} ({item["id"]}) — '
                if not plain.startswith(prefix):
                    continue
                assert item["id"] not in modified
                url = html.escape(item["officialUrl"], quote=True)
                needle = f'&lt;{url}&gt;'.encode("utf-8")
                replacement = f'&lt;<a href="{url}">{url}</a>&gt;'.encode("utf-8")
                assert line.count(needle) == 1
                lines[i] = line.replace(needle, replacement)
                modified.add(item["id"])
        assert modified == set(selected)
        assert b"".join(lines) == new, "unexpected unrelated byte changes"
    assert rows_checked == 116 and anchors_checked == 42
    print(json.dumps({"status": "PASS", "approvedItems": 21, "allItems": 29,
                      "surfaces": 4, "displayRows": rows_checked, "fields": rows_checked * 5,
                      "officialAnchors": anchors_checked, "languageNav": 2,
                      "dataAndReadmeUnchanged": 3, "changedPaths": 2,
                      "actualDeployment": False}, sort_keys=True))


if __name__ == "__main__":
    main()
