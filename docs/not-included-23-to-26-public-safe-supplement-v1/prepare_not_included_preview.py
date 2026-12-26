#!/usr/bin/env python3
"""Preview the exact #907 five-field projection with the existing catalog renderer.

This is an offline view adapter, not a replacement for the legacy v1 configuration
validator, site build, catalog synchronization, or publication.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import html
import json
import pathlib
import urllib.parse

PROJECTION_SHA256 = "9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c"
RENDERER_SHA256 = "e481fbfe1a735f9310803c63e39a93037660f1a26f4e7deafe4bc7f4de9753ea"
UI_SHA256 = "0d1ca2825192c097e89dddcbf7f21566a08bfbf0812653b4ef2108264becf4f1"
FIELDS = {"id", "displayName", "reason", "lastReviewedOn", "officialUrl"}
LANGS = ("en", "ja")
PRESENTATION_HEADING = {"en": "Excluded extensions and packages (candidate preview)", "ja": "非収録の拡張機能・パッケージ（候補プレビュー）"}
PRESENTATION_INTRO = {"en": "The 29 rows below are the reviewed non-included candidate entries, shown without legacy tier classifications.", "ja": "以下の29件は非収録候補の確認済み項目です。旧区分による分類は付けていません。"}
PRESENTATION_TIER = {"en": "Non-included candidates", "ja": "非収録候補"}
PRESENTATION_TIER_INTRO = {"en": "Use the official links for upstream information. The review date shown is the original recorded date.", "ja": "各公式リンクから上流情報を確認できます。最終確認日は元の記録日です。"}
OFFICIAL_LABEL = {"en": "Official link", "ja": "公式リンク"}
DATE_LABEL = {"en": "Last reviewed", "ja": "最終確認日"}


def read_pinned(path: pathlib.Path, sha256: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise ValueError(f"Input differs from the reviewed offline source: {path.name}")
    return data


def load_actual_renderer(path: pathlib.Path) -> dict:
    # The exact catalog source has unrelated application imports and I/O paths.
    # Execute only its unchanged pure display functions in this offline preview;
    # neither the module entry point nor any other function is executed.
    raw = read_pinned(path, RENDERER_SHA256)
    tree = ast.parse(raw, filename=str(path))
    names = {
        "esc", "format_template", "safe_https_url", "_require_bilingual",
        "validate_not_included_config", "render_not_included_section",
    }
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in selected} != names or len(selected) != len(names):
        raise ValueError("Reviewed renderer functions are missing or repeated")
    module = ast.Module(body=selected, type_ignores=[])
    scope = {"html": html, "urllib": urllib}
    exec(compile(module, str(path), "exec"), scope)
    return {name: scope[name] for name in names}


def reviewed_reason(row: dict, lang: str) -> str:
    date = row["lastReviewedOn"]
    suffix = f" ({DATE_LABEL[lang]}: {date})" if lang == "en" else f"（{DATE_LABEL[lang]}：{date}）"
    return row["reason"][lang] + suffix


def load_projection(path: pathlib.Path) -> list[dict]:
    source = json.loads(read_pinned(path, PROJECTION_SHA256))
    rows = source["items"]
    if set(source) != {"items"} or len(rows) != 29 or any(set(row) != FIELDS for row in rows):
        raise ValueError("Expected the complete reviewed five-field 29-row projection")
    if len({row["id"] for row in rows}) != 29:
        raise ValueError("Expected 29 distinct display IDs")
    for row in rows:
        _ = dt.date.fromisoformat(row["lastReviewedOn"])
        for field in ("displayName", "reason"):
            if set(row[field]) != set(LANGS) or not all(isinstance(row[field][l], str) and row[field][l].strip() for l in LANGS):
                raise ValueError(f"Missing bilingual display field: {row['id']}/{field}")
    return rows


def make_preview_view(rows: list[dict], actual: dict) -> dict:
    # A neutral presentation grouping, NOT a classification or a v1 catalog entry.
    # officialLabel is purely UI text, not a product/property from a private row.
    # The existing renderer has three columns, so show the unchanged historic
    # date transparently at the end of each reason cell without altering the source.
    items = []
    for row in rows:
        if not actual["safe_https_url"](row["officialUrl"]):
            raise ValueError(f"Unsafe official URL: {row['id']}")
        items.append({
            "id": row["id"],
            "displayName": dict(row["displayName"]),
            "officialUrl": row["officialUrl"],
            "officialLabel": dict(OFFICIAL_LABEL),
            "reason": {lang: reviewed_reason(row, lang) for lang in LANGS},
        })
    return {
        "schemaVersion": 1,
        "sectionHeading": dict(PRESENTATION_HEADING),
        "sectionIntro": dict(PRESENTATION_INTRO),
        "tiers": [{
            "id": "canonical-non-included-preview",
            "heading": dict(PRESENTATION_TIER),
            "intro": dict(PRESENTATION_TIER_INTRO),
            "items": items,
        }],
    }


def render_preview(projection: pathlib.Path, renderer: pathlib.Path, ui_file: pathlib.Path, lang: str) -> str:
    actual = load_actual_renderer(renderer)
    rows = load_projection(projection)
    ui = json.loads(read_pinned(ui_file, UI_SHA256))
    view = make_preview_view(rows, actual)
    # The unchanged renderer can display a neutral view. The legacy configuration
    # validator still requires two semantic tiers; this view MUST NOT be submitted
    # as site/data/not-included.json or passed to catalog sync as a valid v1 config.
    return actual["render_not_included_section"](view, lang, ui, distributed_names=None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projection", type=pathlib.Path, required=True)
    parser.add_argument("--renderer", type=pathlib.Path, required=True, help="Reviewed public catalog scripts/build_pages.py")
    parser.add_argument("--ui", type=pathlib.Path, required=True, help="Reviewed public catalog site/i18n/ui.json")
    parser.add_argument("--lang", choices=LANGS, required=True)
    args = parser.parse_args()
    print(render_preview(args.projection, args.renderer, args.ui, args.lang))


if __name__ == "__main__":
    main()
