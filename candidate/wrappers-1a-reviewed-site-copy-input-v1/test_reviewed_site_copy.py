#!/usr/bin/env python3
"""Unit tests for wrappers 1A reviewedSite copy candidate (limitations + catalogSummary)."""
import copy
import importlib.util
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT_PATH = HERE / "reviewed-site-copy-input.json"


class Wrappers1AReviewedSiteCopyInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(INPUT_PATH.read_text(encoding="utf-8"))

    def test_boundary_flags_and_no_formal_application(self):
        d = self.doc
        self.assertTrue(d["candidateOnly"])
        self.assertFalse(d["ownerSelectionConfirmed"])
        self.assertFalse(d["productAcceptance"])
        self.assertFalse(d["formalInclusion"])
        self.assertFalse(d["formalPublication"])
        self.assertTrue(d["decisionPremise"]["ownerApprovalRequired"])
        self.assertFalse(d["decisionPremise"]["appliedToFormalCatalog"])

    def test_scope_facts_strictly_1a_auth0_pg15_18_v064(self):
        sf = self.doc["scopeFacts"]
        self.assertEqual(sf["extension"], "wrappers")
        self.assertEqual(sf["version"], "0.6.4")
        self.assertEqual(sf["enabledFdws"], ["auth0_fdw"])
        self.assertEqual(sf["pgMajors"], [15, 16, 17, 18])

    def test_limitations_and_catalog_summary_contract(self):
        frag = self.doc["reviewedSiteFragment"]
        lim = frag["limitations"]
        csum = frag["catalogSummary"]

        for lang in ("en", "ja"):
            self.assertIsInstance(lim[lang], str)
            self.assertTrue(lim[lang].strip())
            self.assertIn("auth0_fdw", lim[lang])
            self.assertIn("0.6.4", lim[lang])
        self.assertIn("15-18", lim["en"])
        self.assertIn("15〜18", lim["ja"])

        for key in ("summary_en", "summary_ja"):
            self.assertIsInstance(csum[key], str)
            self.assertTrue(csum[key].strip())
            self.assertIn("auth0_fdw", csum[key])
            self.assertIn("0.6.4", csum[key])
        self.assertIn("15-18", csum["summary_en"])
        self.assertIn("15〜18", csum["summary_ja"])

        # Ensure no other Supabase FDWs are named in the 1A copy
        all_text = " ".join([lim["en"], lim["ja"], csum["summary_en"], csum["summary_ja"]]).lower()
        for other_fdw in ("stripe", "firebase", "s3_fdw", "bigquery", "clickhouse", "airtable", "logflare", "cognito", "mssql", "redis", "iceberg", "snowflake"):
            self.assertNotIn(other_fdw, all_text, f"Unexpected non-1A FDW mentioned: {other_fdw}")

    def test_optional_live_pr2121_compatibility(self):
        staging_repo = os.environ.get("PGEXTWIN_STAGING_REPO")
        catalog_dir = os.environ.get("PGEXTWIN_CATALOG_DIR")
        if not (staging_repo and catalog_dir):
            return

        pr2121_commit = self.doc["decisionPremise"]["targetPr2121"]["commit"]
        frag = self.doc["reviewedSiteFragment"]
        with tempfile.TemporaryDirectory(prefix="wrappers-reviewed-site-2121-") as td:
            work = Path(td)
            arc = subprocess.check_output(
                [
                    "git",
                    "-C",
                    staging_repo,
                    "archive",
                    "--format=tar",
                    pr2121_commit,
                    "candidate/wrappers-1a-catalog-conditional-input-v1",
                ]
            )
            with tarfile.open(fileobj=io.BytesIO(arc), mode="r:") as tf:
                tf.extractall(work)
            prep_script = work / "candidate/wrappers-1a-catalog-conditional-input-v1/prepare.py"

            # Synthetic build & approvedPackage purely to exercise #2121 prepare.py contract with our real copy fragment
            build = work / "synthetic-build"
            build.mkdir()
            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fixture",
                "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_NAME": "Fixture",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            }
            subprocess.check_call(["git", "init", "-q", str(build)])
            mf = build / "extensions/wrappers/extension.json"
            mf.parent.mkdir(parents=True)
            mf.write_text(
                json.dumps(
                    {
                        "name": "wrappers",
                        "upstream": {"version": "0.6.4", "commit": "1f5b3f6905bd5b2c5d0299957c374994297cf373"},
                        "postgresql": {"majors": [15, 16, 17, 18]},
                    }
                )
            )
            subprocess.check_call(["git", "-C", str(build), "add", "."])
            subprocess.check_call(
                ["git", "-C", str(build), "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic"],
                env=env,
            )

            cat = Path(catalog_dir).resolve()
            reg = json.loads((cat / "registry/current.json").read_bytes())
            pkg = copy.deepcopy(next(q for q in reg["packages"] if q["name"] == "hypopg"))
            pkg["name"] = "wrappers"
            pkg["displayName"] = "Supabase Wrappers"
            pkg["summary"] = frag["catalogSummary"]["summary_en"]
            pkg["routes"] = pkg["routes"][:1]
            r = pkg["routes"][0]
            r["pgMajors"] = [15, 16, 17, 18]
            rel = r["release"]
            rel["version"] = "0.6.4"
            rel["packagingRevision"] = 1
            rel["license"] = "Apache-2.0"
            tag = "wrappers/v0.6.4-windows.1"
            prefix = "https://github.com/pgextwin/build/releases/download/" + tag + "/"
            rel["assets"] = [
                {
                    "aliases": [],
                    "architecture": "x64",
                    "assetId": 900000001 + i,
                    "assetKind": "zip",
                    "assetName": f"wrappers-v0.6.4-pg{pg}-windows-x64.zip",
                    "bytes": 123,
                    "downloadUrl": prefix + f"wrappers-v0.6.4-pg{pg}-windows-x64.zip",
                    "pgMajor": pg,
                    "releaseId": 900000000,
                    "releaseTag": tag,
                    "repositoryId": 1512723678,
                    "sha256": "1" * 64,
                    "zipProfile": "standard",
                }
                for i, pg in enumerate([15, 16, 17, 18])
            ]
            rel["evidenceRefs"] = [
                {"kind": k, "sha256": "2" * 64, "url": prefix + "TEST-" + k}
                for k in ["license", "provenance", "sbom"]
            ]
            spec = importlib.util.spec_from_file_location("compile_feed_compat", cat / "tools/registry-v1/compile_feed.py")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            provider = next(x for x in reg["providers"] if x["id"] == r["providerId"])
            rel["approval"] = {"status": "approved", "reviewedBy": "fixture-only", "reviewedAt": "2027-01-01", "reviewDigest": None}
            rel["approval"]["reviewDigest"] = mod.compute_approval_binding("wrappers", provider, r)

            completed = {
                "ownerSelection": "1A",
                "ownerSelectionConfirmed": True,
                "productionBuildCommit": subprocess.check_output(["git", "-C", str(build), "rev-parse", "HEAD"], text=True).strip(),
                "productionBuildManifestBlob": subprocess.check_output(["git", "-C", str(build), "rev-parse", "HEAD:extensions/wrappers/extension.json"], text=True).strip(),
                "approvedPackage": pkg,
                "reviewedSite": {
                    "meta": {
                        "officialUrl": "https://github.com/supabase/wrappers",
                        "upstreamUpdatedOn": "2026-12-31",
                        "packagePublishedOn": "2027-01-01",
                        "hasPatches": False,
                    },
                    "summaryJa": frag["catalogSummary"]["summary_ja"],
                    "legacyCategories": ["integration-fdw"],
                    "limitations": frag["limitations"],
                    "catalogSummary": frag["catalogSummary"],
                },
            }
            comp_path = work / "completed.json"
            comp_path.write_text(json.dumps(completed, ensure_ascii=False))
            out_dir = work / "out"
            res = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(prep_script),
                    "--catalog",
                    str(cat),
                    "--build",
                    str(build),
                    "--completed-input",
                    str(comp_path),
                    "--output",
                    str(out_dir),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(res.stdout[res.stdout.rfind('\n{\n') + 1:])
            self.assertEqual(payload["checksCompleted"], 7)
            self.assertTrue(payload["prepared"])
            lim_written = json.loads((out_dir / "site/data/package-limitations.json").read_bytes())["packages"]["wrappers"]
            self.assertEqual(lim_written, frag["limitations"])
            csum_written = next(
                x for x in json.loads((out_dir / "site/data/catalog-summaries.json").read_bytes())["items"]
                if x["id"] == "wrappers"
            )
            self.assertEqual(csum_written["summary_en"], frag["catalogSummary"]["summary_en"])
            self.assertEqual(csum_written["summary_ja"], frag["catalogSummary"]["summary_ja"])


if __name__ == "__main__":
    unittest.main()
