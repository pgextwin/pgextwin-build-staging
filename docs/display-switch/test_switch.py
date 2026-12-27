"""Offline review only. Accept a #1198 manifest or a local catalog checkout."""
import hashlib
import html
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()


def render(rows, lang):
    page = ET.Element("html", lang=lang)
    ET.SubElement(ET.SubElement(page, "head"), "meta", charset="utf-8")
    body = ET.SubElement(page, "body")
    for row in rows:
        item = ET.SubElement(body, "article", id=row["id"])
        ET.SubElement(item, "a", href=row["officialUrl"]).text = row["displayName"][lang]
        ET.SubElement(item, "p").text = row["reason"][lang]
        ET.SubElement(item, "time").text = row["lastReviewedOn"]
    return ET.tostring(page, encoding="utf-8")


def audit(source):
    manifest = read(Path(__file__).with_name("manifest.json"))
    if source.is_dir():
        rows = read(source / "site/data/not-included.json")["items"]
        watch = [x["id"] for x in read(source / "site/data/official-watch.json")["items"]]
    else:
        public = read(source)
        rows = [x["seed"] for x in public["entries"]]
        watch = public["watch"]
    ids = [x["id"] for x in rows]
    assert len(set(ids)) == len(rows) == 29 and set(ids).isdisjoint(watch)
    ready = []
    for lang, md in [("en", "README.md"), ("ja", "README_ja.md")]:
        missing = [x["id"] for x in rows if any(
            not x.get(k, {}).get(lang, "").strip() for k in ("displayName", "reason"))]
        print(lang, "missing", len(missing), missing)
        assert not missing
        articles = ET.fromstring(render(rows, lang)).findall("body/article")
        assert [a.get("id") for a in articles] == ids
        for a, x in zip(articles, rows):
            assert a.findtext("a") == x["displayName"][lang]
            assert a.find("a").get("href") == x["officialUrl"]
            assert a.findtext("p") == x["reason"][lang]
            assert a.findtext("time") == x["lastReviewedOn"]
        if source.is_dir():
            for path in (source / md, source / "site" / lang / "index.html"):
                data = path.read_text(encoding="utf-8")
                lines = (html.unescape(data) if path.suffix == ".html" else data).splitlines()
                for x in rows:
                    line = f'- {x["displayName"][lang]} ({x["id"]}) — {x["reason"][lang]} <{x["officialUrl"]}>'
                    assert lines.count(line) == 1, (path, x["id"])
    for x in rows:
        url = urlsplit(x["officialUrl"])
        assert url.scheme == "https" and url.hostname
        date.fromisoformat(x["lastReviewedOn"])
        ready.append(dict(id=x["id"], sha256=digest(x), switchInputReady=True))
    assert ready == manifest["entries"]
    print("PASS switch inputs", len(ready), "/29")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimization")
    audit(Path(sys.argv[1]))
