#!/usr/bin/env python3
"""Deterministic winget and Scoop manifest generator for pgextwin CLI.

Generates submission-ready manifests strictly from explicit official release inputs
(version, HTTPS asset URL, SHA-256, release date, and SPDX license). Refuses
fabricated, placeholder, non-HTTPS, or staging/draft URLs unless
--allow-test-fixture is explicitly passed for offline testing.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
PACKAGE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-]*\.[A-Za-z0-9][A-Za-z0-9\-]*$")
LICENSE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-+ ]*$")

FORBIDDEN_URL_TOKENS = (
    "pgextwin-build-staging",
    "private-prep",
    "localhost",
    "127.0.0.1",
    "example.com",
    "example.org",
    "example.net",
)

DEFAULT_HOMEPAGE = "https://pgextwin.github.io/catalog/"
DEFAULT_REPO_URL = "https://github.com/pgextwin/catalog"
DEFAULT_PACKAGE_ID = "pgextwin.pgextwin"
DEFAULT_PUBLISHER = "pgextwin"
DEFAULT_PACKAGE_NAME = "pgextwin"
DEFAULT_SHORT_DESCRIPTION = (
    "Windows CLI for pgextwin — unofficial Windows x64 binaries for PostgreSQL 15-19 extensions."
)


class ValidationError(ValueError):
    """Raised when a required release input fails validation."""


def validate_inputs(
    *,
    version: str,
    asset_url: str,
    sha256: str,
    release_date: str,
    license_id: str,
    package_id: str,
    homepage: str,
    repo_url: str,
    installer_type: str,
    allow_test_fixture: bool,
) -> dict[str, str]:
    if not SEMVER_RE.match(version):
        raise ValidationError(
            f"Invalid --version '{version}': must be strict SemVer X.Y.Z without leading 'v'."
        )

    parsed_url = urlparse(asset_url)
    if parsed_url.scheme != "https" or not parsed_url.netloc or not parsed_url.path:
        raise ValidationError(f"Invalid --asset-url '{asset_url}': must be a valid https:// URL.")

    lowered_url = asset_url.lower()
    if not allow_test_fixture:
        for token in FORBIDDEN_URL_TOKENS:
            if token in lowered_url:
                raise ValidationError(
                    f"Rejected --asset-url '{asset_url}': contains forbidden staging/example token '{token}'. "
                    "Pass --allow-test-fixture only for offline fixture tests."
                )

    expected_suffix = ".exe" if installer_type == "portable" else ".zip"
    if not parsed_url.path.lower().endswith(expected_suffix):
        raise ValidationError(
            f"Invalid --asset-url '{asset_url}': expected path ending with '{expected_suffix}' "
            f"for --installer-type '{installer_type}'."
        )

    if not SHA256_RE.match(sha256):
        raise ValidationError(
            f"Invalid --sha256 '{sha256}': must be exactly 64 hexadecimal characters."
        )
    if not allow_test_fixture and set(sha256.lower()) <= {"0", "f"}:
        raise ValidationError(
            f"Rejected --sha256 '{sha256}': dummy/placeholder hash is not allowed without --allow-test-fixture."
        )

    try:
        dt.date.fromisoformat(release_date)
    except ValueError as exc:
        raise ValidationError(
            f"Invalid --release-date '{release_date}': must be a valid YYYY-MM-DD calendar date."
        ) from exc

    if not license_id or not LICENSE_RE.match(license_id.strip()):
        raise ValidationError(
            f"Invalid --license '{license_id}': must be a non-empty SPDX license identifier."
        )

    if not PACKAGE_ID_RE.match(package_id):
        raise ValidationError(
            f"Invalid --package-id '{package_id}': must match Publisher.Package (e.g. pgextwin.pgextwin)."
        )

    for label, url in (("--homepage", homepage), ("--repo-url", repo_url)):
        p = urlparse(url)
        if p.scheme != "https" or not p.netloc:
            raise ValidationError(f"Invalid {label} '{url}': must be a valid https:// URL.")

    return {
        "version": version,
        "asset_url": asset_url,
        "sha256_upper": sha256.upper(),
        "sha256_lower": sha256.lower(),
        "release_date": release_date,
        "license": license_id.strip(),
        "package_id": package_id,
        "homepage": homepage,
        "repo_url": repo_url,
        "installer_type": installer_type,
    }


def _yaml_scalar(value: str) -> str:
    if any(ch in value for ch in (":", "#", "{", "}", "[", "]", ",", "&", "*", "?", "|", ">", "!", "%", "@", "`", '"', "'")):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return value


def render_winget_manifests(
    *,
    version: str,
    asset_url: str,
    sha256_upper: str,
    release_date: str,
    license_id: str,
    package_id: str,
    publisher: str,
    package_name: str,
    homepage: str,
    repo_url: str,
    short_description: str,
    installer_type: str,
    bin_name: str,
) -> dict[str, str]:
    version_yaml = "\n".join(
        [
            "# yaml-language-server: $schema=https://aka.ms/winget-manifest.version.1.6.0.schema.json",
            f"PackageIdentifier: {package_id}",
            f"PackageVersion: {version}",
            "DefaultLocale: en-US",
            "ManifestType: version",
            "ManifestVersion: 1.6.0",
            "",
        ]
    )

    installer_lines = [
        "# yaml-language-server: $schema=https://aka.ms/winget-manifest.installer.1.6.0.schema.json",
        f"PackageIdentifier: {package_id}",
        f"PackageVersion: {version}",
        f"InstallerType: {installer_type}",
        "Commands:",
        f"  - {Path(bin_name).stem}",
        f"ReleaseDate: {release_date}",
        "Installers:",
        "  - Architecture: x64",
        f"    InstallerUrl: {asset_url}",
        f"    InstallerSha256: {sha256_upper}",
    ]
    if installer_type == "zip":
        installer_lines.extend(
            [
                "    NestedInstallerType: portable",
                "    NestedInstallerFiles:",
                f"      - RelativeFilePath: {bin_name}",
                f"        PortableCommandAlias: {Path(bin_name).stem}",
            ]
        )
    installer_lines.extend(
        [
            "ManifestType: installer",
            "ManifestVersion: 1.6.0",
            "",
        ]
    )
    installer_yaml = "\n".join(installer_lines)

    locale_yaml = "\n".join(
        [
            "# yaml-language-server: $schema=https://aka.ms/winget-manifest.defaultLocale.1.6.0.schema.json",
            f"PackageIdentifier: {package_id}",
            f"PackageVersion: {version}",
            "PackageLocale: en-US",
            f"Publisher: {_yaml_scalar(publisher)}",
            f"PublisherUrl: {repo_url}",
            f"PackageName: {_yaml_scalar(package_name)}",
            f"PackageUrl: {homepage}",
            f"License: {_yaml_scalar(license_id)}",
            f"ShortDescription: {_yaml_scalar(short_description)}",
            f"Moniker: {Path(bin_name).stem}",
            "Tags:",
            "  - postgresql",
            "  - postgres",
            "  - extensions",
            "  - cli",
            "  - windows",
            "ManifestType: defaultLocale",
            "ManifestVersion: 1.6.0",
            "",
        ]
    )

    return {
        f"{package_id}.yaml": version_yaml,
        f"{package_id}.installer.yaml": installer_yaml,
        f"{package_id}.locale.en-US.yaml": locale_yaml,
    }


def render_scoop_manifest(
    *,
    version: str,
    asset_url: str,
    sha256_lower: str,
    license_id: str,
    homepage: str,
    repo_url: str,
    short_description: str,
    bin_name: str,
) -> str:
    autoupdate_url = asset_url.replace(version, "$version")
    manifest: dict[str, Any] = {
        "version": version,
        "description": short_description,
        "homepage": homepage,
        "license": license_id,
        "architecture": {
            "64bit": {
                "url": asset_url,
                "hash": sha256_lower,
            }
        },
        "bin": bin_name,
        "checkver": {
            "url": f"{repo_url}/releases",
            "regex": r"cli-v([\d.]+)",
        },
        "autoupdate": {
            "architecture": {
                "64bit": {
                    "url": autoupdate_url,
                }
            },
            "hash": {
                "url": "$baseurl/SHA256SUMS.txt",
            },
        },
    }
    return json.dumps(manifest, indent=4, ensure_ascii=False) + "\n"


def generate(
    *,
    version: str,
    asset_url: str,
    sha256: str,
    release_date: str,
    license_id: str,
    output_dir: Path,
    target: str = "all",
    package_id: str = DEFAULT_PACKAGE_ID,
    publisher: str = DEFAULT_PUBLISHER,
    package_name: str = DEFAULT_PACKAGE_NAME,
    homepage: str = DEFAULT_HOMEPAGE,
    repo_url: str = DEFAULT_REPO_URL,
    short_description: str = DEFAULT_SHORT_DESCRIPTION,
    installer_type: str = "portable",
    bin_name: str = "pgextwin.exe",
    allow_test_fixture: bool = False,
) -> dict[str, Any]:
    validated = validate_inputs(
        version=version,
        asset_url=asset_url,
        sha256=sha256,
        release_date=release_date,
        license_id=license_id,
        package_id=package_id,
        homepage=homepage,
        repo_url=repo_url,
        installer_type=installer_type,
        allow_test_fixture=allow_test_fixture,
    )

    written_files: list[dict[str, str]] = []

    if target in ("all", "winget"):
        pub_part, pkg_part = validated["package_id"].split(".", 1)
        winget_dir = output_dir / "winget" / pub_part[0].lower() / pub_part / pkg_part / validated["version"]
        winget_dir.mkdir(parents=True, exist_ok=True)
        files = render_winget_manifests(
            version=validated["version"],
            asset_url=validated["asset_url"],
            sha256_upper=validated["sha256_upper"],
            release_date=validated["release_date"],
            license_id=validated["license"],
            package_id=validated["package_id"],
            publisher=publisher,
            package_name=package_name,
            homepage=validated["homepage"],
            repo_url=validated["repo_url"],
            short_description=short_description,
            installer_type=validated["installer_type"],
            bin_name=bin_name,
        )
        for filename, content in files.items():
            dest = winget_dir / filename
            dest.write_text(content, encoding="utf-8", newline="\n")
            written_files.append(
                {
                    "channel": "WINGET",
                    "path": str(dest),
                    "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                }
            )

    if target in ("all", "scoop"):
        scoop_dir = output_dir / "scoop"
        scoop_dir.mkdir(parents=True, exist_ok=True)
        scoop_content = render_scoop_manifest(
            version=validated["version"],
            asset_url=validated["asset_url"],
            sha256_lower=validated["sha256_lower"],
            license_id=validated["license"],
            homepage=validated["homepage"],
            repo_url=validated["repo_url"],
            short_description=short_description,
            bin_name=bin_name,
        )
        dest = scoop_dir / f"{Path(bin_name).stem}.json"
        dest.write_text(scoop_content, encoding="utf-8", newline="\n")
        written_files.append(
            {
                "channel": "SCOOP",
                "path": str(dest),
                "sha256": hashlib.sha256(scoop_content.encode("utf-8")).hexdigest(),
            }
        )

    return {
        "status": "OK",
        "version": validated["version"],
        "target": target,
        "allowTestFixture": allow_test_fixture,
        "generatedFiles": written_files,
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate submission-ready winget and Scoop manifests for pgextwin CLI."
    )
    parser.add_argument("--version", required=True, help="Official SemVer X.Y.Z (e.g. 1.0.0)")
    parser.add_argument(
        "--asset-url",
        required=True,
        help="Official GitHub Release HTTPS asset URL (e.g. https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe)",
    )
    parser.add_argument("--sha256", required=True, help="64-hex SHA-256 of the official release asset")
    parser.add_argument("--release-date", required=True, help="Official release date YYYY-MM-DD")
    parser.add_argument("--license", required=True, dest="license_id", help="Exact SPDX license ID (e.g. MIT)")
    parser.add_argument("--output-dir", required=True, type=Path, help="Destination directory for generated manifests")
    parser.add_argument("--target", choices=("all", "winget", "scoop"), default="all")
    parser.add_argument("--package-id", default=DEFAULT_PACKAGE_ID)
    parser.add_argument("--publisher", default=DEFAULT_PUBLISHER)
    parser.add_argument("--package-name", default=DEFAULT_PACKAGE_NAME)
    parser.add_argument("--homepage", default=DEFAULT_HOMEPAGE)
    parser.add_argument("--repo-url", default=DEFAULT_REPO_URL)
    parser.add_argument("--short-description", default=DEFAULT_SHORT_DESCRIPTION)
    parser.add_argument("--installer-type", choices=("portable", "zip"), default="portable")
    parser.add_argument("--bin-name", default="pgextwin.exe")
    parser.add_argument(
        "--allow-test-fixture",
        action="store_true",
        help="Allow example/fixture URLs and dummy hashes during offline unit testing only.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        result = generate(
            version=args.version,
            asset_url=args.asset_url,
            sha256=args.sha256,
            release_date=args.release_date,
            license_id=args.license_id,
            output_dir=args.output_dir,
            target=args.target,
            package_id=args.package_id,
            publisher=args.publisher,
            package_name=args.package_name,
            homepage=args.homepage,
            repo_url=args.repo_url,
            short_description=args.short_description,
            installer_type=args.installer_type,
            bin_name=args.bin_name,
            allow_test_fixture=args.allow_test_fixture,
        )
    except ValidationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
