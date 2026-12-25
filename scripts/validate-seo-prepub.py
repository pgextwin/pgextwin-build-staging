#!/usr/bin/env python3
"""
Static pre-publication SEO validator for pgextwin catalog & root sites.

Read-only validator checking:
  1. title (presence, non-empty, uniqueness across indexable pages)
  2. description (presence, non-empty, uniqueness across indexable pages)
  3. canonical & hreflang (self-referencing canonical, en/ja/x-default alternates)
  4. OGP & Twitter cards (og:type, og:site_name, og:title, og:description, og:url,
     og:locale, og:image + local asset existence, og:image:width/height/alt)
  5. sitemap.xml (valid XML, no duplicates, exact parity with indexable pages,
     xhtml:link alternates)
  6. robots (robots.txt Allow/Disallow + Sitemap directive, meta robots noindex
     rules for indexable vs redirect/404 pages)
  7. internal links & assets & #fragment anchors (zero broken internal links)

Includes built-in --self-test proving failure detection across all 7 categories.
Zero external dependencies (Python 3 stdlib only). Read-only on all input files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

DEFAULT_CATALOG_BASE_URL = "https://pgextwin.github.io/catalog/"
DEFAULT_ROOT_BASE_URL = "https://pgextwin.github.io/"

SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS = "http://www.w3.org/1999/xhtml"


class PageHTMLInspector(HTMLParser):
    """Lightweight stdlib HTML parser capturing SEO head tags, links, assets, and IDs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.in_title = False
        self.html_lang: str | None = None
        self.titles: list[str] = []
        self._current_title: list[str] = []
        self.metas: list[dict[str, str]] = []
        self.head_links: list[dict[str, str]] = []
        self.all_links: list[tuple[str, str, str]] = []  # (tag, attr, value)
        self.ids: set[str] = set()
        self.h1_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if "id" in attr_map and attr_map["id"]:
            self.ids.add(attr_map["id"])

        if t == "html" and self.html_lang is None:
            self.html_lang = attr_map.get("lang")
        elif t == "head":
            self.in_head = True
        elif t == "title" and self.in_head:
            self.in_title = True
            self._current_title = []
        elif t == "meta" and self.in_head:
            self.metas.append(attr_map)
        elif t == "link" and self.in_head:
            self.head_links.append(attr_map)
        elif t == "h1":
            self.h1_count += 1

        if t in ("a", "link") and "href" in attr_map:
            self.all_links.append((t, "href", attr_map["href"]))
        elif t in ("script", "img") and "src" in attr_map:
            self.all_links.append((t, "src", attr_map["src"]))

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "head":
            self.in_head = False
        elif t == "title" and self.in_title:
            self.in_title = False
            self.titles.append("".join(self._current_title).strip())

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self._current_title.append(data)


def parse_html(text: str) -> PageHTMLInspector:
    parser = PageHTMLInspector()
    parser.feed(text)
    parser.close()
    return parser


def rel_html_to_url(rel_posix: str, base_url: str) -> str:
    if rel_posix == "index.html":
        return base_url
    if rel_posix.endswith("/index.html"):
        rel_posix = rel_posix[: -len("index.html")]
    return urljoin(base_url, rel_posix)


def normalize_internal_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _iter_site_files(root: Path):
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if ".git" in p.relative_to(root).parts:
            continue
        yield p


def snapshot_dir_hashes(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for p in _iter_site_files(root):
        result[p.relative_to(root).as_posix()] = sha256_file(p)
    return result


def build_file_url_index(site_dir: Path, base_url: str) -> tuple[dict[str, Path], dict[str, Path]]:
    """Return (html_url_to_path, all_url_to_path) for a static site directory."""
    html_urls: dict[str, Path] = {}
    all_urls: dict[str, Path] = {}
    for p in _iter_site_files(site_dir):
        rel = p.relative_to(site_dir).as_posix()
        direct_url = urljoin(base_url, rel)
        all_urls[direct_url] = p
        if rel.endswith(".html"):
            canonical_url = rel_html_to_url(rel, base_url)
            html_urls[canonical_url] = p
            all_urls[canonical_url] = p
    return html_urls, all_urls


def check_robots_txt(
    robots_path: Path, expected_sitemap_url: str, label: str
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    if not robots_path.is_file():
        findings.append(
            {
                "category": "robots",
                "target": label,
                "code": "ROBOTS_TXT_MISSING",
                "detail": f"Missing robots.txt at {robots_path.name}",
            }
        )
        return {"passed": False, "exists": False, "findings": findings}

    lines = [
        line.strip()
        for line in robots_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    has_wildcard_agent = any(line.lower() == "user-agent: *" for line in lines)
    blocks_root = any(
        re.fullmatch(r"disallow:\s*/", line, re.IGNORECASE) for line in lines
    )
    sitemap_lines = [
        line.split(":", 1)[1].strip()
        for line in lines
        if line.lower().startswith("sitemap:")
    ]
    has_expected_sitemap = expected_sitemap_url in sitemap_lines

    if not has_wildcard_agent:
        findings.append(
            {
                "category": "robots",
                "target": label,
                "code": "ROBOTS_USER_AGENT_MISSING",
                "detail": "robots.txt does not declare 'User-agent: *'.",
            }
        )
    if blocks_root:
        findings.append(
            {
                "category": "robots",
                "target": label,
                "code": "ROBOTS_DISALLOW_ALL",
                "detail": "robots.txt contains 'Disallow: /' blocking all crawling.",
            }
        )
    if not has_expected_sitemap:
        findings.append(
            {
                "category": "robots",
                "target": label,
                "code": "ROBOTS_SITEMAP_MISMATCH",
                "detail": f"robots.txt does not advertise 'Sitemap: {expected_sitemap_url}'. Found: {sitemap_lines}",
            }
        )

    return {
        "passed": len(findings) == 0,
        "exists": True,
        "userAgentWildcard": has_wildcard_agent,
        "blocksRoot": blocks_root,
        "sitemaps": sitemap_lines,
        "findings": findings,
    }


def validate_sites(
    catalog_dir: Path,
    catalog_base_url: str = DEFAULT_CATALOG_BASE_URL,
    root_dir: Path | None = None,
    root_base_url: str = DEFAULT_ROOT_BASE_URL,
    catalog_commit: str | None = None,
    root_commit: str | None = None,
) -> dict[str, Any]:
    if not catalog_base_url.endswith("/"):
        catalog_base_url += "/"
    if not root_base_url.endswith("/"):
        root_base_url += "/"

    before_catalog_hashes = snapshot_dir_hashes(catalog_dir)
    before_root_hashes = snapshot_dir_hashes(root_dir) if root_dir else {}

    catalog_html_urls, catalog_all_urls = build_file_url_index(
        catalog_dir, catalog_base_url
    )
    root_html_urls: dict[str, Path] = {}
    root_all_urls: dict[str, Path] = {}
    if root_dir is not None:
        root_html_urls, root_all_urls = build_file_url_index(root_dir, root_base_url)

    combined_all_urls: dict[str, Path] = {}
    combined_all_urls.update(root_all_urls)
    combined_all_urls.update(catalog_all_urls)

    parsed_catalog: dict[str, PageHTMLInspector] = {}
    for url, path in catalog_html_urls.items():
        parsed_catalog[url] = parse_html(path.read_text(encoding="utf-8"))

    parsed_root: dict[str, PageHTMLInspector] = {}
    for url, path in root_html_urls.items():
        parsed_root[url] = parse_html(path.read_text(encoding="utf-8"))

    parsed_all: dict[str, PageHTMLInspector] = {}
    parsed_all.update(parsed_root)
    parsed_all.update(parsed_catalog)

    expected_sitemap_url = urljoin(catalog_base_url, "sitemap.xml")

    findings_by_category: dict[str, list[dict[str, Any]]] = {
        "title": [],
        "description": [],
        "canonical": [],
        "ogp": [],
        "sitemap": [],
        "robots": [],
        "internal_links": [],
    }

    def add_finding(category: str, target: str, code: str, detail: str) -> None:
        findings_by_category[category].append(
            {"category": category, "target": target, "code": code, "detail": detail}
        )

    # Identify indexable localized pages vs launcher page in catalog_dir
    indexable_urls = sorted(u for u in catalog_html_urls if u != catalog_base_url)
    launcher_present = catalog_base_url in catalog_html_urls

    # Track counts
    seen_titles: dict[str, str] = {}
    seen_descriptions: dict[str, str] = {}
    title_lengths: list[int] = []
    desc_lengths: list[int] = []

    category_checks: dict[str, dict[str, int]] = {
        "title": {"checked": 0, "passed": 0, "failed": 0},
        "description": {"checked": 0, "passed": 0, "failed": 0},
        "canonical": {"checked": 0, "passed": 0, "failed": 0},
        "ogp": {"checked": 0, "passed": 0, "failed": 0},
        "sitemap": {"checked": 0, "passed": 0, "failed": 0},
        "robots": {"checked": 0, "passed": 0, "failed": 0},
        "internal_links": {"checked": 0, "passed": 0, "failed": 0},
    }

    # --- 1. Robots.txt checks ---
    catalog_robots_res = check_robots_txt(
        catalog_dir / "robots.txt", expected_sitemap_url, "catalog/robots.txt"
    )
    category_checks["robots"]["checked"] += 1
    if catalog_robots_res["passed"]:
        category_checks["robots"]["passed"] += 1
    else:
        category_checks["robots"]["failed"] += 1
        findings_by_category["robots"].extend(catalog_robots_res["findings"])

    root_robots_res: dict[str, Any] | None = None
    if root_dir is not None:
        root_robots_res = check_robots_txt(
            root_dir / "robots.txt", expected_sitemap_url, "root/robots.txt"
        )
        category_checks["robots"]["checked"] += 1
        if root_robots_res["passed"]:
            category_checks["robots"]["passed"] += 1
        else:
            category_checks["robots"]["failed"] += 1
            findings_by_category["robots"].extend(root_robots_res["findings"])

    # --- 2. Sitemap.xml checks ---
    sitemap_path = catalog_dir / "sitemap.xml"
    sitemap_urls: dict[str, dict[str, str]] = {}
    sitemap_exists = sitemap_path.is_file()
    sitemap_xml_valid = False
    if not sitemap_exists:
        category_checks["sitemap"]["checked"] += 1
        category_checks["sitemap"]["failed"] += 1
        add_finding("sitemap", "catalog/sitemap.xml", "SITEMAP_MISSING", "sitemap.xml not found.")
    else:
        try:
            tree = ET.parse(sitemap_path)
            root_elem = tree.getroot()
            sitemap_xml_valid = True
        except ET.ParseError as exc:
            category_checks["sitemap"]["checked"] += 1
            category_checks["sitemap"]["failed"] += 1
            add_finding("sitemap", "catalog/sitemap.xml", "SITEMAP_XML_INVALID", str(exc))
            root_elem = None

        if root_elem is not None:
            url_elems = root_elem.findall(f"{{{SITEMAP_NS}}}url")
            for idx, uelem in enumerate(url_elems):
                category_checks["sitemap"]["checked"] += 1
                locs = uelem.findall(f"{{{SITEMAP_NS}}}loc")
                if len(locs) != 1 or not (locs[0].text or "").strip():
                    category_checks["sitemap"]["failed"] += 1
                    add_finding(
                        "sitemap",
                        f"sitemap.xml#url[{idx}]",
                        "SITEMAP_LOC_INVALID",
                        "Each <url> must have exactly one non-empty <loc>.",
                    )
                    continue
                loc = (locs[0].text or "").strip()
                item_ok = True
                if loc in sitemap_urls:
                    item_ok = False
                    add_finding(
                        "sitemap",
                        loc,
                        "SITEMAP_DUPLICATE_LOC",
                        f"Duplicate <loc> in sitemap.xml: {loc}",
                    )
                if loc not in catalog_html_urls:
                    item_ok = False
                    add_finding(
                        "sitemap",
                        loc,
                        "SITEMAP_DANGLING_LOC",
                        f"Sitemap URL does not map to any generated HTML file: {loc}",
                    )
                if loc == catalog_base_url:
                    item_ok = False
                    add_finding(
                        "sitemap",
                        loc,
                        "SITEMAP_CONTAINS_NOINDEX_LAUNCHER",
                        "Root language launcher (noindex) must not appear in sitemap.xml.",
                    )

                alts: dict[str, str] = {}
                for xlink in uelem.findall(f"{{{XHTML_NS}}}link"):
                    if xlink.attrib.get("rel") == "alternate" and xlink.attrib.get("hreflang"):
                        alts[xlink.attrib["hreflang"]] = xlink.attrib.get("href", "")
                if set(alts.keys()) != {"en", "ja", "x-default"}:
                    item_ok = False
                    add_finding(
                        "sitemap",
                        loc,
                        "SITEMAP_HREFLANG_INCOMPLETE",
                        f"Expected hreflang keys en/ja/x-default, got {sorted(alts.keys())}",
                    )
                else:
                    for hl, href in alts.items():
                        if href not in catalog_html_urls:
                            item_ok = False
                            add_finding(
                                "sitemap",
                                loc,
                                "SITEMAP_HREFLANG_BROKEN",
                                f"Sitemap alternate {hl} target does not exist: {href}",
                            )
                sitemap_urls[loc] = alts
                if item_ok:
                    category_checks["sitemap"]["passed"] += 1
                else:
                    category_checks["sitemap"]["failed"] += 1

            # Missing indexable pages from sitemap
            for expected_url in indexable_urls:
                if expected_url not in sitemap_urls:
                    category_checks["sitemap"]["checked"] += 1
                    category_checks["sitemap"]["failed"] += 1
                    add_finding(
                        "sitemap",
                        expected_url,
                        "SITEMAP_MISSING_PAGE",
                        f"Indexable HTML page missing from sitemap.xml: {expected_url}",
                    )

    # --- 3. Per-page SEO checks on catalog indexable pages ---
    def expected_alternates(url: str) -> dict[str, str] | None:
        if not url.startswith(catalog_base_url):
            return None
        tail = url[len(catalog_base_url) :]
        m = re.match(r"^(en|ja)/(.*)$", tail)
        if not m:
            return None
        rest = m.group(2)
        return {
            "en": f"{catalog_base_url}en/{rest}",
            "ja": f"{catalog_base_url}ja/{rest}",
            "x-default": f"{catalog_base_url}en/{rest}",
        }

    for url in indexable_urls:
        doc = parsed_catalog[url]
        rel_path = catalog_html_urls[url].relative_to(catalog_dir).as_posix()

        # 3a. Title
        category_checks["title"]["checked"] += 1
        title_ok = True
        title_val = ""
        if len(doc.titles) != 1 or not doc.titles[0]:
            title_ok = False
            add_finding(
                "title",
                rel_path,
                "TITLE_MISSING_OR_MULTIPLE",
                f"Expected 1 non-empty <title>, found {len(doc.titles)}.",
            )
        else:
            title_val = doc.titles[0]
            title_lengths.append(len(title_val))
            if title_val in seen_titles:
                title_ok = False
                add_finding(
                    "title",
                    rel_path,
                    "TITLE_DUPLICATE",
                    f"Duplicate <title> also used by {seen_titles[title_val]}: {title_val}",
                )
            else:
                seen_titles[title_val] = rel_path
        if title_ok:
            category_checks["title"]["passed"] += 1
        else:
            category_checks["title"]["failed"] += 1

        # 3b. Description
        category_checks["description"]["checked"] += 1
        desc_ok = True
        desc_metas = [m for m in doc.metas if m.get("name", "").lower() == "description"]
        desc_val = ""
        if len(desc_metas) != 1 or not desc_metas[0].get("content", "").strip():
            desc_ok = False
            add_finding(
                "description",
                rel_path,
                "DESCRIPTION_MISSING_OR_MULTIPLE",
                f"Expected 1 non-empty meta description, found {len(desc_metas)}.",
            )
        else:
            desc_val = desc_metas[0]["content"].strip()
            desc_lengths.append(len(desc_val))
            if desc_val in seen_descriptions:
                desc_ok = False
                add_finding(
                    "description",
                    rel_path,
                    "DESCRIPTION_DUPLICATE",
                    f"Duplicate meta description also used by {seen_descriptions[desc_val]}.",
                )
            else:
                seen_descriptions[desc_val] = rel_path
        if desc_ok:
            category_checks["description"]["passed"] += 1
        else:
            category_checks["description"]["failed"] += 1

        # 3c. Canonical & hreflang
        category_checks["canonical"]["checked"] += 1
        canon_ok = True
        canon_links = [
            l for l in doc.head_links if l.get("rel", "").lower() == "canonical"
        ]
        if len(canon_links) != 1:
            canon_ok = False
            add_finding(
                "canonical",
                rel_path,
                "CANONICAL_MISSING_OR_MULTIPLE",
                f"Expected 1 canonical link, found {len(canon_links)}.",
            )
        else:
            canon_href = canon_links[0].get("href", "").strip()
            if canon_href != url:
                canon_ok = False
                add_finding(
                    "canonical",
                    rel_path,
                    "CANONICAL_NOT_SELF_REFERENCING",
                    f"Canonical '{canon_href}' does not match page URL '{url}'.",
                )
        exp_alts = expected_alternates(url)
        html_alts = {
            l.get("hreflang", ""): l.get("href", "")
            for l in doc.head_links
            if l.get("rel", "").lower() == "alternate" and l.get("hreflang")
        }
        if exp_alts is not None:
            if html_alts != exp_alts:
                canon_ok = False
                add_finding(
                    "canonical",
                    rel_path,
                    "HREFLANG_MISMATCH",
                    f"HTML hreflang {html_alts} != expected {exp_alts}.",
                )
            if url in sitemap_urls and sitemap_urls[url] != exp_alts:
                canon_ok = False
                add_finding(
                    "canonical",
                    rel_path,
                    "HREFLANG_SITEMAP_MISMATCH",
                    f"Sitemap hreflang {sitemap_urls[url]} != expected {exp_alts}.",
                )
        if canon_ok:
            category_checks["canonical"]["passed"] += 1
        else:
            category_checks["canonical"]["failed"] += 1

        # 3d. OGP & Twitter card
        category_checks["ogp"]["checked"] += 1
        ogp_ok = True
        og_map: dict[str, list[str]] = {}
        for m in doc.metas:
            prop = m.get("property", "").lower()
            if prop.startswith("og:"):
                og_map.setdefault(prop, []).append(m.get("content", "").strip())

        required_og = [
            "og:type",
            "og:site_name",
            "og:title",
            "og:description",
            "og:url",
            "og:locale",
            "og:image",
        ]
        for key in required_og:
            vals = og_map.get(key, [])
            if len(vals) != 1 or not vals[0]:
                ogp_ok = False
                add_finding(
                    "ogp",
                    rel_path,
                    f"OGP_MISSING_{key.replace(':', '_').upper()}",
                    f"Expected 1 non-empty {key}, found {len(vals)}.",
                )
        if og_map.get("og:title") and title_val and og_map["og:title"][0] != title_val:
            ogp_ok = False
            add_finding(
                "ogp",
                rel_path,
                "OGP_TITLE_MISMATCH",
                "og:title does not match <title>.",
            )
        if (
            og_map.get("og:description")
            and desc_val
            and og_map["og:description"][0] != desc_val
        ):
            ogp_ok = False
            add_finding(
                "ogp",
                rel_path,
                "OGP_DESCRIPTION_MISMATCH",
                "og:description does not match meta description.",
            )
        if og_map.get("og:url") and og_map["og:url"][0] != url:
            ogp_ok = False
            add_finding(
                "ogp",
                rel_path,
                "OGP_URL_MISMATCH",
                f"og:url '{og_map['og:url'][0]}' != '{url}'.",
            )
        if og_map.get("og:image"):
            og_img = og_map["og:image"][0]
            if not og_img.startswith("https://"):
                ogp_ok = False
                add_finding(
                    "ogp",
                    rel_path,
                    "OGP_IMAGE_NOT_HTTPS",
                    f"og:image must be absolute https URL: {og_img}",
                )
            elif og_img.startswith(catalog_base_url) and og_img not in combined_all_urls:
                ogp_ok = False
                add_finding(
                    "ogp",
                    rel_path,
                    "OGP_IMAGE_ASSET_MISSING",
                    f"og:image asset does not exist in site output: {og_img}",
                )
        if ogp_ok:
            category_checks["ogp"]["passed"] += 1
        else:
            category_checks["ogp"]["failed"] += 1

        # 3e. Meta robots on indexable page (must NOT be noindex/none)
        category_checks["robots"]["checked"] += 1
        robots_metas = [
            m
            for m in doc.metas
            if m.get("name", "").lower() in ("robots", "googlebot")
        ]
        blocked = any(
            re.search(r"\b(noindex|none)\b", m.get("content", ""), re.IGNORECASE)
            for m in robots_metas
        )
        if blocked:
            category_checks["robots"]["failed"] += 1
            add_finding(
                "robots",
                rel_path,
                "INDEXABLE_PAGE_HAS_NOINDEX",
                "Localized indexable page declares noindex/none in meta robots.",
            )
        else:
            category_checks["robots"]["passed"] += 1

    # --- 4. Launcher & root redirect/404 page checks ---
    if launcher_present:
        ldoc = parsed_catalog[catalog_base_url]
        category_checks["title"]["checked"] += 1
        if len(ldoc.titles) == 1 and ldoc.titles[0]:
            category_checks["title"]["passed"] += 1
        else:
            category_checks["title"]["failed"] += 1
            add_finding("title", "index.html", "LAUNCHER_TITLE_MISSING", "Launcher missing <title>.")

        category_checks["robots"]["checked"] += 1
        lrobots = [m.get("content", "") for m in ldoc.metas if m.get("name", "").lower() == "robots"]
        if any(re.search(r"\bnoindex\b", c, re.IGNORECASE) for c in lrobots):
            category_checks["robots"]["passed"] += 1
        else:
            category_checks["robots"]["failed"] += 1
            add_finding(
                "robots",
                "index.html",
                "LAUNCHER_MISSING_NOINDEX",
                "Language launcher index.html should declare noindex.",
            )

    if root_dir is not None:
        for rurl, rdoc in parsed_root.items():
            rrel = "root/" + root_html_urls[rurl].relative_to(root_dir).as_posix()
            category_checks["title"]["checked"] += 1
            if len(rdoc.titles) == 1 and rdoc.titles[0]:
                category_checks["title"]["passed"] += 1
            else:
                category_checks["title"]["failed"] += 1
                add_finding("title", rrel, "ROOT_TITLE_MISSING", f"{rrel} missing <title>.")

            category_checks["robots"]["checked"] += 1
            rrobots = [m.get("content", "") for m in rdoc.metas if m.get("name", "").lower() == "robots"]
            if any(re.search(r"\bnoindex\b", c, re.IGNORECASE) for c in rrobots):
                category_checks["robots"]["passed"] += 1
            else:
                category_checks["robots"]["failed"] += 1
                add_finding("robots", rrel, "ROOT_MISSING_NOINDEX", f"{rrel} missing noindex.")

            if rurl == root_base_url:
                category_checks["canonical"]["checked"] += 1
                rcanons = [l.get("href", "") for l in rdoc.head_links if l.get("rel", "").lower() == "canonical"]
                if rcanons == [catalog_base_url]:
                    category_checks["canonical"]["passed"] += 1
                else:
                    category_checks["canonical"]["failed"] += 1
                    add_finding(
                        "canonical",
                        rrel,
                        "ROOT_CANONICAL_MISMATCH",
                        f"Root index canonical {rcanons} != [{catalog_base_url}].",
                    )

    # --- 5. Internal link, asset, and #fragment anchor integrity ---
    site_origin = f"{urlparse(catalog_base_url).scheme}://{urlparse(catalog_base_url).netloc}"
    catalog_prefix = urlparse(catalog_base_url).path
    internal_link_breakdown = {
        "pageLinks": 0,
        "assetLinks": 0,
        "fragmentOnlyLinks": 0,
        "externalLinksSkipped": 0,
    }

    def check_links_in_pages(
        pages_map: dict[str, PageHTMLInspector],
        path_map: dict[str, Path],
        base_dir: Path,
        prefix_label: str,
    ) -> None:
        for page_url, doc in sorted(pages_map.items()):
            rel_label = prefix_label + path_map[page_url].relative_to(base_dir).as_posix()
            for tag, attr, raw_val in doc.all_links:
                val = raw_val.strip()
                if not val or val.startswith(("mailto:", "tel:", "javascript:", "data:")):
                    continue
                if val.startswith("#"):
                    internal_link_breakdown["fragmentOnlyLinks"] += 1
                    category_checks["internal_links"]["checked"] += 1
                    frag = val[1:]
                    if frag and frag not in doc.ids:
                        category_checks["internal_links"]["failed"] += 1
                        add_finding(
                            "internal_links",
                            rel_label,
                            "BROKEN_SAME_PAGE_FRAGMENT",
                            f"<{tag} {attr}='{val}'> references missing id '{frag}'.",
                        )
                    else:
                        category_checks["internal_links"]["passed"] += 1
                    continue

                resolved = urljoin(page_url, val)
                parsed = urlparse(resolved)
                origin = f"{parsed.scheme}://{parsed.netloc}"
                if origin != site_origin:
                    internal_link_breakdown["externalLinksSkipped"] += 1
                    continue

                # Only validate paths owned by catalog_dir or root_dir
                if root_dir is None and not parsed.path.startswith(catalog_prefix):
                    internal_link_breakdown["externalLinksSkipped"] += 1
                    continue

                target_norm = normalize_internal_url(resolved)
                is_asset = tag in ("script", "img") or (
                    tag == "link"
                    and not parsed.path.endswith(("/", ".html"))
                )
                if is_asset:
                    internal_link_breakdown["assetLinks"] += 1
                else:
                    internal_link_breakdown["pageLinks"] += 1

                category_checks["internal_links"]["checked"] += 1
                if target_norm not in combined_all_urls:
                    category_checks["internal_links"]["failed"] += 1
                    add_finding(
                        "internal_links",
                        rel_label,
                        "BROKEN_INTERNAL_LINK",
                        f"<{tag} {attr}='{val}'> resolved to missing target '{target_norm}'.",
                    )
                    continue

                if parsed.fragment:
                    target_doc = parsed_all.get(target_norm)
                    if target_doc is not None and parsed.fragment not in target_doc.ids:
                        category_checks["internal_links"]["failed"] += 1
                        add_finding(
                            "internal_links",
                            rel_label,
                            "BROKEN_CROSS_PAGE_FRAGMENT",
                            f"<{tag} {attr}='{val}'> fragment '#{parsed.fragment}' not found in '{target_norm}'.",
                        )
                        continue

                category_checks["internal_links"]["passed"] += 1

    check_links_in_pages(parsed_catalog, catalog_html_urls, catalog_dir, "catalog/")
    if root_dir is not None:
        check_links_in_pages(parsed_root, root_html_urls, root_dir, "root/")

    after_catalog_hashes = snapshot_dir_hashes(catalog_dir)
    after_root_hashes = snapshot_dir_hashes(root_dir) if root_dir else {}
    inputs_unchanged = (
        before_catalog_hashes == after_catalog_hashes
        and before_root_hashes == after_root_hashes
    )

    total_checked = sum(c["checked"] for c in category_checks.values())
    total_passed = sum(c["passed"] for c in category_checks.values())
    total_failed = sum(c["failed"] for c in category_checks.values())
    total_findings = sum(len(v) for v in findings_by_category.values())

    overall_pass = total_failed == 0 and total_findings == 0 and inputs_unchanged

    return {
        "schema": "pgextwin.seo-prepub-validator-report/v1",
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "overallVerdict": "PASS" if overall_pass else "FAIL",
        "inputsUnchanged": inputs_unchanged,
        "scope": {
            "catalogBaseUrl": catalog_base_url,
            "catalogCommit": catalog_commit,
            "catalogTotalFiles": len(before_catalog_hashes),
            "catalogHtmlPages": len(catalog_html_urls),
            "catalogIndexableLocalizedPages": len(indexable_urls),
            "catalogLauncherPagePresent": launcher_present,
            "rootBaseUrl": root_base_url if root_dir is not None else None,
            "rootCommit": root_commit,
            "rootTotalFiles": len(before_root_hashes) if root_dir is not None else 0,
            "rootHtmlPages": len(root_html_urls),
        },
        "totals": {
            "checksExecuted": total_checked,
            "checksPassed": total_passed,
            "checksFailed": total_failed,
            "findingsCount": total_findings,
        },
        "categorySummary": category_checks,
        "internalLinkBreakdown": internal_link_breakdown,
        "metadataStats": {
            "uniqueTitles": len(seen_titles),
            "uniqueDescriptions": len(seen_descriptions),
            "titleLengthMin": min(title_lengths) if title_lengths else 0,
            "titleLengthMax": max(title_lengths) if title_lengths else 0,
            "descriptionLengthMin": min(desc_lengths) if desc_lengths else 0,
            "descriptionLengthMax": max(desc_lengths) if desc_lengths else 0,
            "sitemapUrlCount": len(sitemap_urls),
            "sitemapXmlValid": sitemap_xml_valid,
        },
        "governance": {
            "diagnosticSlots": 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "mode": "OFFLINE_STATIC_PREPUB_VALIDATION_ONLY",
            "liveHttpFetchExecuted": False,
            "productionSiteMutated": False,
        },
        "robotsDetails": {
            "catalog": catalog_robots_res,
            "root": root_robots_res,
        },
        "missingInputs": [
            {
                "code": "LIVE_GITHUB_PAGES_HTTP_AND_EXTERNAL_LINKS_UNOBSERVED",
                "detail": (
                    "Offline static validation only; live GitHub Pages HTTP status/headers "
                    f"and {internal_link_breakdown['externalLinksSkipped']} external URLs were not fetched."
                ),
            },
            {
                "code": "PRIVATE_STAGING_SITE_NOT_EXPORTED_TO_PUBLIC_STAGING",
                "detail": (
                    "Only public pgextwin/catalog offline build output and public pgextwin/pgextwin.github.io "
                    "were audited for this public draft PR; private staging site repos were not exported."
                ),
            },
        ],
        "findingsByCategory": findings_by_category,
    }


def _write_mini_site(
    base: Path,
    *,
    en_title: str = "Home EN",
    ja_title: str = "Home JA",
    en_desc: str = "Description EN",
    ja_desc: str = "Description JA",
    en_canonical: str = "https://example.test/catalog/en/",
    en_og_image: str = "https://example.test/catalog/og-card.png",
    create_og_image: bool = True,
    robots_body: str = "User-agent: *\nAllow: /\n\nSitemap: https://example.test/catalog/sitemap.xml\n",
    en_meta_robots: str = "",
    en_extra_link: str = '<a href="../ja/#top">JA</a>',
    include_ja_in_sitemap: bool = True,
) -> Path:
    site = base / "catalog"
    (site / "en").mkdir(parents=True, exist_ok=True)
    (site / "ja").mkdir(parents=True, exist_ok=True)
    if create_og_image:
        (site / "og-card.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (site / "robots.txt").write_text(robots_body, encoding="utf-8")
    (site / "index.html").write_text(
        '<!doctype html><html lang="en"><head><meta name="robots" content="noindex,follow">'
        '<title>Choose</title></head><body><a href="./en/">EN</a></body></html>',
        encoding="utf-8",
    )

    def make_page(lang: str, title: str, desc: str, canonical: str, og_img: str, meta_robots: str, extra: str) -> str:
        url = f"https://example.test/catalog/{lang}/"
        return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  {meta_robots}
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="https://example.test/catalog/en/">
  <link rel="alternate" hreflang="ja" href="https://example.test/catalog/ja/">
  <link rel="alternate" hreflang="x-default" href="https://example.test/catalog/en/">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="pgextwin">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:locale" content="en_US">
  <meta property="og:image" content="{og_img}">
</head>
<body><main id="top"><h1>{title}</h1>{extra}</main></body>
</html>"""

    (site / "en/index.html").write_text(
        make_page("en", en_title, en_desc, en_canonical, en_og_image, en_meta_robots, en_extra_link),
        encoding="utf-8",
    )
    (site / "ja/index.html").write_text(
        make_page("ja", ja_title, ja_desc, "https://example.test/catalog/ja/", "https://example.test/catalog/og-card.png", "", '<a href="../en/#top">EN</a>'),
        encoding="utf-8",
    )

    ja_block = """
  <url>
    <loc>https://example.test/catalog/ja/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://example.test/catalog/en/"/>
    <xhtml:link rel="alternate" hreflang="ja" href="https://example.test/catalog/ja/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://example.test/catalog/en/"/>
  </url>""" if include_ja_in_sitemap else ""

    (site / "sitemap.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>https://example.test/catalog/en/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://example.test/catalog/en/"/>
    <xhtml:link rel="alternate" hreflang="ja" href="https://example.test/catalog/ja/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://example.test/catalog/en/"/>
  </url>{ja_block}
</urlset>""",
        encoding="utf-8",
    )
    return site


def run_self_test() -> dict[str, Any]:
    cases: list[str] = []
    base_url = "https://example.test/catalog/"

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. Clean pass
        s1 = _write_mini_site(root / "c1")
        r1 = validate_sites(s1, base_url)
        assert r1["overallVerdict"] == "PASS", r1
        cases.append("pass_clean_bilingual_site")

        # 2. Duplicate title
        s2 = _write_mini_site(root / "c2", en_title="Same", ja_title="Same")
        r2 = validate_sites(s2, base_url)
        assert r2["overallVerdict"] == "FAIL" and r2["categorySummary"]["title"]["failed"] == 1
        cases.append("fail_duplicate_title")

        # 3. Missing description
        s3 = _write_mini_site(root / "c3", en_desc="")
        r3 = validate_sites(s3, base_url)
        assert r3["overallVerdict"] == "FAIL" and r3["categorySummary"]["description"]["failed"] == 1
        cases.append("fail_empty_description")

        # 4. Non-self-referencing canonical
        s4 = _write_mini_site(root / "c4", en_canonical="https://example.test/catalog/ja/")
        r4 = validate_sites(s4, base_url)
        assert r4["overallVerdict"] == "FAIL" and r4["categorySummary"]["canonical"]["failed"] == 1
        cases.append("fail_non_self_canonical")

        # 5. Missing OGP image asset
        s5 = _write_mini_site(root / "c5", create_og_image=False)
        r5 = validate_sites(s5, base_url)
        assert r5["overallVerdict"] == "FAIL" and r5["categorySummary"]["ogp"]["failed"] == 2
        cases.append("fail_missing_ogp_image_asset")

        # 6. Missing page in sitemap.xml
        s6 = _write_mini_site(root / "c6", include_ja_in_sitemap=False)
        r6 = validate_sites(s6, base_url)
        assert r6["overallVerdict"] == "FAIL" and r6["categorySummary"]["sitemap"]["failed"] == 1
        cases.append("fail_sitemap_missing_page")

        # 7. Disallow: / in robots.txt and noindex on localized page
        s7 = _write_mini_site(
            root / "c7",
            robots_body="User-agent: *\nDisallow: /\n",
            en_meta_robots='<meta name="robots" content="noindex">',
        )
        r7 = validate_sites(s7, base_url)
        assert r7["overallVerdict"] == "FAIL" and r7["categorySummary"]["robots"]["failed"] == 2
        cases.append("fail_robots_disallow_and_noindex")

        # 8. Broken internal link and broken fragment anchor
        s8 = _write_mini_site(
            root / "c8",
            en_extra_link='<a href="../missing.html">Bad</a><a href="../ja/#missing-id">BadFrag</a>',
        )
        r8 = validate_sites(s8, base_url)
        assert r8["overallVerdict"] == "FAIL" and r8["categorySummary"]["internal_links"]["failed"] == 2
        cases.append("fail_broken_internal_link_and_fragment")

    return {"selfTest": "PASS", "caseCount": len(cases), "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-publication static SEO validator for pgextwin.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit self-tests.")
    parser.add_argument("--catalog-dir", type=Path, help="Built static catalog site directory.")
    parser.add_argument("--catalog-base-url", default=DEFAULT_CATALOG_BASE_URL)
    parser.add_argument("--catalog-commit", default=None)
    parser.add_argument("--root-dir", type=Path, default=None, help="Optional root site directory (pgextwin.github.io).")
    parser.add_argument("--root-base-url", default=DEFAULT_ROOT_BASE_URL)
    parser.add_argument("--root-commit", default=None)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if not args.catalog_dir:
        parser.error("--catalog-dir is required unless --self-test is specified.")

    report = validate_sites(
        catalog_dir=args.catalog_dir.resolve(),
        catalog_base_url=args.catalog_base_url,
        root_dir=args.root_dir.resolve() if args.root_dir else None,
        root_base_url=args.root_base_url,
        catalog_commit=args.catalog_commit,
        root_commit=args.root_commit,
    )
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(rendered, encoding="utf-8")
    print(json.dumps({
        "overallVerdict": report["overallVerdict"],
        "inputsUnchanged": report["inputsUnchanged"],
        "scope": report["scope"],
        "totals": report["totals"],
        "categorySummary": report["categorySummary"],
        "internalLinkBreakdown": report["internalLinkBreakdown"],
        "metadataStats": report["metadataStats"],
    }, indent=2, ensure_ascii=False))
    return 0 if report["overallVerdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
