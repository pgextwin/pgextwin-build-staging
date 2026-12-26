#!/usr/bin/env python3
"""Prepare a two-surface offline display input, keeping the legacy watch policy separate.

The 29 five-field rows are the complete non-included candidate list.
The five existing public self-build route notes retain their old validated identity
and never contribute to that count. No production v1 configuration is generated.
"""
from __future__ import annotations

import argparse
import ast
import copy
import json
from pathlib import Path
from types import SimpleNamespace

import prepare_not_included_preview as preview

# All paths are the reviewed existing public catalog at the same retained
# commit as #912. No new acquisition and no code or data written by this adapter.
LEGACY_PINS = {
    "scripts/sync_not_included_readme.py": "4d371fd39ad5e05efd4952ff957348c8b49f7e4402b790cf0e3c3f140bbe5fc5",
    "site/data/not-included.json": "ed962aceaaaebcd29a86d0a638949b79bd6c96d70c47176803537c5227edb855",
    "index.json": "3a33534875060c86badcef047403ed9324a656fb5293b4e3bed87f35a53e0a18",
    "external/direct-get.json": "66ca95f43b9d419ba264111e9f5197299b7d9c2963b1703e412509b1ce702378",
    "external/standalone-get.json": "a49efe381f4afa69c80b601476918b933afff91cfcfafd3a737c1c3bc2124b1e",
    "external/official-windows-watch-baseline.json": "02192d75a3df214d3b9a92393205f0f8a7275a61349b8652b1a8017506626244",
}
WATCH_ID = "official-not-adopted-self-built"
NON_INCLUDED_GROUP_ID = "canonical-non-included-preview"
SPLIT_TITLE = {
    "en": "Non-included candidates and separate official-build notes (preview)",
    "ja": "非収録候補と独立した公式ビルド注記（プレビュー）",
}
SPLIT_INTRO = {
    "en": "The first group is the 29-entry canonical non-included candidate list. The second group preserves the five existing self-build route notes separately and is not part of the non-included count.",
    "ja": "最初の区分は正本の非収録候補29件です。次の区分は既存の自前ビルド経路に関する注記5件であり、非収録件数には含めません。",
}


def load_actual_sync(catalog_root: Path, renderer: dict) -> dict:
    for relative, sha256 in LEGACY_PINS.items():
        preview.read_pinned(catalog_root / relative, sha256)
    path = catalog_root / "scripts/sync_not_included_readme.py"
    tree = ast.parse(path.read_bytes(), filename=str(path))
    function_names = {"_md_escape", "validate_against_catalog", "render_readme_section"}
    constant_names = {"BEGIN_MARKER", "END_MARKER", "TABLE_HEADERS"}
    # Exact pure functions and literal UI constants from the unchanged source.
    # Do not import the full application or invoke sync/write entry points.
    selected = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in function_names:
            selected.append(node)
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in constant_names:
            ast.literal_eval(node.value)
            selected.append(node)
    if len(selected) != len(function_names) + len(constant_names):
        raise ValueError("Reviewed sync functions or display constants missing")
    scope = {"Path": Path, "json": json, "build_pages": SimpleNamespace(**renderer)}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), scope)
    return {name: scope[name] for name in function_names | constant_names}


def make_split_view(projection: Path, renderer_path: Path, catalog_root: Path) -> dict:
    renderer = preview.load_actual_renderer(renderer_path)
    sync = load_actual_sync(catalog_root, renderer)
    legacy = json.loads((catalog_root / "site/data/not-included.json").read_bytes())
    # Preserve and run both existing policy validators on the actual legacy
    # input and its actual old catalog ledgers. No validators are relaxed.
    renderer["validate_not_included_config"](legacy)
    legacy_errors = sync["validate_against_catalog"](catalog_root, legacy)
    if legacy_errors:
        raise ValueError("Original legacy catalog policy is not valid: " + "; ".join(legacy_errors))

    canonical_rows = preview.load_projection(projection)
    canonical_view = preview.make_preview_view(canonical_rows, renderer)
    old_tiers = {tier["id"]: tier for tier in legacy["tiers"]}
    watch_tier = old_tiers[WATCH_ID]

    official = json.loads((catalog_root / "external/official-windows-watch-baseline.json").read_bytes())["knownOfficial"]
    direct = json.loads((catalog_root / "external/direct-get.json").read_bytes())["records"]
    distributed = set(json.loads((catalog_root / "index.json").read_bytes())["extensions"])
    watch_expected = set(official) - {record["extension"] for record in direct}
    watch_ids = {row["id"] for row in watch_tier["items"]}
    canonical_ids = {row["id"] for row in canonical_rows}
    # This is the real public old route differential, not a guessed classification.
    if watch_ids != watch_expected or len(watch_ids) != 5 or watch_ids & canonical_ids:
        raise ValueError("Validated reference watch rows cannot be separated exactly")
    if not {row["id"] for row in old_tiers["cli-unsupported"]["items"]}.issubset(canonical_ids):
        raise ValueError("Legacy CLI-unsupported IDs are not all accounted for by the canonical candidate list")

    # Presentation-only view, with one explicit non-included group and one
    # unchanged legacy route tier. It is not submitted as a valid v1 config.
    view = copy.deepcopy(canonical_view)
    view["sectionHeading"] = dict(SPLIT_TITLE)
    view["sectionIntro"] = dict(SPLIT_INTRO)
    view["tiers"].append(copy.deepcopy(watch_tier))
    return {
        "renderer": renderer, "sync": sync, "view": view, "canonical_rows": canonical_rows,
        "legacy": legacy, "watch_tier": watch_tier, "watch_ids": watch_ids,
        "distributed_names": distributed, "canonical_ids": canonical_ids,
    }


def render_split(projection: Path, renderer_path: Path, ui_path: Path, catalog_root: Path,
                 lang: str, output_format: str) -> str:
    data = make_split_view(projection, renderer_path, catalog_root)
    if output_format == "html":
        ui = json.loads(preview.read_pinned(ui_path, preview.UI_SHA256))
        return data["renderer"]["render_not_included_section"](
            data["view"], lang, ui, distributed_names=data["distributed_names"]
        )
    if output_format == "readme":
        return data["sync"]["render_readme_section"](data["view"], lang)
    raise ValueError("Expected html or readme")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--projection", required=True, type=Path)
    p.add_argument("--renderer", required=True, type=Path)
    p.add_argument("--ui", required=True, type=Path)
    p.add_argument("--catalog-root", required=True, type=Path, help="Retained existing public catalog snapshot (read-only)")
    p.add_argument("--lang", choices=preview.LANGS, required=True)
    p.add_argument("--format", choices=("html", "readme"), required=True)
    a = p.parse_args()
    print(render_split(a.projection, a.renderer, a.ui, a.catalog_root, a.lang, a.format))


if __name__ == "__main__":
    main()
