import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CANDIDATE_DIR = Path(__file__).resolve().parent
SPEC_PATH = CANDIDATE_DIR / "apply-input-1a.json"
CLI_PATH = CANDIDATE_DIR / "apply_1a.py"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-B", str(CLI_PATH), *args],
        capture_output=True,
        text=True,
    )


class Wrappers1AApplyInputTest(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    def _make_binding(self, td: Path, default_sha: str, pg=18, **overrides) -> Path:
        payload = {
            "decisionPremise": "1A",
            "sourceCommit": self.spec["source"]["commit"],
            "lockSha256": self.spec["source"]["lockSha256"],
            "target": self.spec["decisionPremise"]["target"],
            "pgMajor": pg,
            "enabledFdws": ["auth0_fdw"],
            "sha256": default_sha,
        }
        payload.update(overrides)
        p = td / f"binding-pg{pg}.json"
        p.write_text(json.dumps(payload), encoding="utf-8")
        return p

    def _make_bindings(self, td, sha, **last_overrides):
        return [self._make_binding(td, sha, pg=pg, **(last_overrides if pg == 18 else {}))
                for pg in (15, 16, 17, 18)]

    @staticmethod
    def _binding_args(paths):
        return [arg for path in paths for arg in ("--binding", str(path))]

    def test_spec_premise_pins_and_procedures(self):
        premise = self.spec["decisionPremise"]
        self.assertEqual(premise["option"], "1A")
        self.assertTrue(premise["ownerApprovalRequired"])
        self.assertFalse(premise["ownerSelectionConfirmed"])
        self.assertEqual(premise["enabledFdws"], ["auth0_fdw"])
        self.assertEqual(premise["pgMajors"], [15, 16, 17, 18])
        self.assertTrue(premise["pg19ExcludedExperimentalOnly"])
        self.assertTrue(self.spec["noticeGenerationAndSupply"]["failClosedWithoutOriginal"])
        self.assertFalse(self.spec["noticeGenerationAndSupply"]["expectedNoticeSha256FromHistoricalReceipts"])
        self.assertGreaterEqual(len(self.spec["noticeGenerationAndSupply"]["generationSteps"]), 5)
        self.assertEqual(len(self.spec["postShaMatchSteps"]), 3)
        # Base template must not pre-populate THIRD-PARTY-NOTICES.md
        lic_paths = [f["repositoryPath"] for f in self.spec["extensionBase1A"]["license"]["files"]]
        self.assertNotIn("licenses/THIRD-PARTY-NOTICES.md", lic_paths)

    def test_no_args_fail_closed(self):
        r = run_cli()
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["decisionPremise"], "1A")
        self.assertFalse(d["ownerSelectionConfirmed"])
        self.assertFalse(d["bundleCandidateEmitted"])
        self.assertIsNone(d["candidateLicenseFile"])
        self.assertIsNone(d["candidateZipRow"])
        self.assertIsNone(d["candidateExtensionJson"])

    def test_pg_only_without_original_fail_closed(self):
        for pg in ("15", "16", "17", "18"):
            r = run_cli("--pg", pg)
            self.assertEqual(r.returncode, 0, r.stderr)
            d = json.loads(r.stdout)
            self.assertEqual(d["pgMajor"], int(pg))
            self.assertFalse(d["bundleCandidateEmitted"])
            self.assertIsNone(d["candidateExtensionJson"])

    def test_rejects_out_of_scope_pg(self):
        for pg in ("14", "19"):
            r = run_cli("--pg", pg)
            self.assertNotEqual(r.returncode, 0)

    def test_rejects_half_pair_and_output_dir_without_original(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            orig = td / "notice.txt"
            orig.write_bytes(b"notice\n")
            bindings = self._binding_args(self._make_bindings(td, hashlib.sha256(b"notice\n").hexdigest()))
            self.assertNotEqual(run_cli("--pg", "18", "--original", str(orig)).returncode, 0)
            self.assertNotEqual(run_cli("--pg", "18", *bindings).returncode, 0)
            self.assertNotEqual(run_cli("--original", str(orig), *bindings).returncode, 0)
            out_dir = td / "out"
            self.assertNotEqual(run_cli("--pg", "18", "--output-dir", str(out_dir)).returncode, 0)
            self.assertFalse(out_dir.exists())

    def test_rejects_symlink_empty_and_mismatched_binding(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            orig = td / "notice.txt"
            data = b"verified-notice-bytes\n"
            orig.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()

            sym = td / "sym.txt"
            sym.symlink_to(orig)
            good_bindings = self._binding_args(self._make_bindings(td, sha))
            self.assertNotEqual(
                run_cli("--pg", "18", "--original", str(sym), *good_bindings).returncode, 0
            )

            empty = td / "empty.txt"
            empty.write_bytes(b"")
            empty_bindings = self._binding_args(self._make_bindings(td, hashlib.sha256(b"").hexdigest()))
            self.assertNotEqual(
                run_cli("--pg", "18", "--original", str(empty), *empty_bindings).returncode, 0
            )

            for bad_kwargs in (
                {"decisionPremise": "1B"},
                {"pgMajor": 17},
                {"enabledFdws": ["auth0_fdw", "s3_fdw"]},
                {"sourceCommit": "0" * 40},
                {"lockSha256": "0" * 64},
                {"target": "x86_64-unknown-linux-gnu"},
                {"pgMajor": 18.0},
                {"sha256": "0" * 64},
            ):
                bindings = self._binding_args(self._make_bindings(td, sha, **bad_kwargs))
                out_dir = td / f"out_{list(bad_kwargs.keys())[0]}"
                r = run_cli("--pg", "18", "--original", str(orig), *bindings, "--output-dir", str(out_dir))
                self.assertNotEqual(r.returncode, 0)
                self.assertFalse(out_dir.exists())

    def test_valid_original_emits_and_materializes_without_approval(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            orig = td / "notice.txt"
            data = b"Apache-2.0 [{\"crate\":\"auth0\"}]\nFull notice text\n"
            orig.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            bindings = self._binding_args(self._make_bindings(td, sha))

            out_dir = td / "materialized"
            r = run_cli("--pg", "16", "--original", str(orig), *bindings, "--output-dir", str(out_dir))
            self.assertEqual(r.returncode, 0, r.stderr)
            d = json.loads(r.stdout)
            self.assertTrue(d["bundleCandidateEmitted"])
            self.assertTrue(d["originalIdentityCompared"])
            self.assertEqual(d["verifiedBindingPgMajors"], [15, 16, 17, 18])
            self.assertEqual(d["noticeSha256"], sha)
            self.assertEqual(d["candidateLicenseFile"]["sha256"], sha)
            self.assertEqual(d["candidateZipRow"]["destination"], "THIRD-PARTY-NOTICES.md")
            self.assertTrue(d["candidateOnly"])
            self.assertFalse(d["ownerSelectionConfirmed"])
            self.assertFalse(d["formalInclusion"])
            self.assertFalse(d["formalRedistribution"])
            self.assertEqual((out_dir / "licenses/THIRD-PARTY-NOTICES.md").read_bytes(), data)
            ext = json.loads((out_dir / "extension.1a.candidate.json").read_text(encoding="utf-8"))
            self.assertTrue(ext["aggregateNoticeOriginalSupplied"])
            self.assertEqual(ext["decisionPremise"], "1A")
            self.assertFalse(ext["ownerSelectionConfirmed"])
            # Refuses to overwrite existing directory
            r2 = run_cli("--pg", "16", "--original", str(orig), *bindings, "--output-dir", str(out_dir))
            self.assertNotEqual(r2.returncode, 0)


    def test_real_supplied_original_pg15_to_18_end_to_end(self):
        sup = CANDIDATE_DIR / "supplied-notice"
        orig = sup / "THIRD_PARTY_NOTICES.txt"
        rec = json.loads((sup / "generation-record.json").read_text(encoding="utf-8"))
        raw = orig.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        self.assertEqual(len(raw), rec["suppliedOriginal"]["bytes"])
        self.assertEqual(sha, rec["suppliedOriginal"]["sha256"])
        self.assertEqual(sha, self.spec["noticeGenerationAndSupply"]["suppliedOriginalRecord"]["sha256"])
        self.assertNotIn(b"/home/spark", raw)
        self.assertNotIn(b"wrappers-notice-work", raw)
        self.assertEqual(rec["checks"]["nonDevClosureCount"], 209)
        self.assertEqual(rec["checks"]["licenseTextsCount"], 121)
        self.assertTrue(rec["checks"]["cargoDenyLicensesOk"])

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            bindings = self._binding_args([sup / f"binding-pg{pg}.json" for pg in (15, 16, 17, 18)])
            for pg in (15, 16, 17, 18):
                out_dir = td / f"pg{pg}"
                r = run_cli("--pg", str(pg), "--original", str(orig), *bindings, "--output-dir", str(out_dir))
                self.assertEqual(r.returncode, 0, r.stderr)
                d = json.loads(r.stdout)
                self.assertTrue(d["bundleCandidateEmitted"])
                self.assertTrue(d["originalIdentityCompared"])
                self.assertEqual(d["verifiedBindingPgMajors"], [15, 16, 17, 18])
                self.assertEqual(d["pgMajor"], pg)
                self.assertEqual(d["noticeBytes"], len(raw))
                self.assertEqual(d["noticeSha256"], sha)
                self.assertTrue(d["candidateOnly"])
                self.assertFalse(d["ownerSelectionConfirmed"])
                self.assertFalse(d["productAcceptance"])
                self.assertFalse(d["formalInclusion"])
                self.assertFalse(d["formalRedistribution"])
                self.assertEqual((out_dir / "licenses/THIRD-PARTY-NOTICES.md").read_bytes(), raw)
                ext = json.loads((out_dir / "extension.1a.candidate.json").read_text(encoding="utf-8"))
                self.assertTrue(ext["candidateOnly"])
                self.assertFalse(ext["ownerSelectionConfirmed"])
                self.assertTrue(ext["aggregateNoticeOriginalSupplied"])
                self.assertEqual(ext["license"]["files"][-1]["sha256"], sha)
                self.assertEqual(ext["packaging"]["files"][-1]["destination"], "THIRD-PARTY-NOTICES.md")
                self.assertIn("aggregateNoticeOriginalSupplied=true", ext["packaging"]["packageInfo"])
                self.assertEqual(ext["build"]["toolchain"]["pgrxVersion"], "0.19.2")

    def test_central_build_fields_and_lf_deterministic_renderer(self):
        # Verify Finding (3): build.toolchain and packaging.packageInfo present in base template
        base_ext = self.spec["extensionBase1A"]
        self.assertEqual(
            base_ext["build"]["toolchain"],
            {"kind": "pgrx", "pgrxVersion": "0.19.2", "rustToolchain": "1.97.1"},
        )
        self.assertTrue(base_ext["build"]["upstreamSourceModified"])
        self.assertIn("aggregateNoticeOriginalSupplied=false", base_ext["packaging"]["packageInfo"])
        self.assertIn("candidateOnly=true", base_ext["packaging"]["packageInfo"])
        self.assertIn("centralRuntimeReady=false", base_ext["packaging"]["packageInfo"])

        # Verify Finding (2): explicit LF/UTF-8-no-BOM renderer and no CRLF in supplied notice
        step4 = self.spec["noticeGenerationAndSupply"]["generationSteps"][3]
        self.assertIn("adapter1897Alignment", step4)
        self.assertIn("Do NOT use PowerShell Add-Content", step4["format"])
        raw = (CANDIDATE_DIR / "supplied-notice/THIRD_PARTY_NOTICES.txt").read_bytes()
        self.assertNotIn(b"\r", raw)

        # Verify render_deterministic_notice strips CRLF and host manifest_path
        sys.path.insert(0, str(CANDIDATE_DIR))
        try:
            import apply_1a
            sample = {
                "licenses": [
                    {
                        "id": "MIT",
                        "text": "Line1\r\nLine2\r\n",
                        "used_by": [
                            {"crate": {"name": "b", "version": "1.0.0", "manifest_path": "D:\\temp\\b"}},
                            {"crate": {"name": "a", "version": "0.1.0", "manifest_path": "/home/user/a"}},
                        ],
                    }
                ]
            }
            rendered = apply_1a.render_deterministic_notice(sample)
            self.assertNotIn(b"\r", rendered)
            self.assertNotIn(b"manifest_path", rendered)
            self.assertNotIn(b"/home/user", rendered)
            self.assertEqual(
                rendered,
                b'MIT [{"name":"a","version":"0.1.0"},{"name":"b","version":"1.0.0"}]\nLine1\nLine2\n',
            )
        finally:
            sys.path.remove(str(CANDIDATE_DIR))

        # Verify Finding (1): per-PG 4-slot measurements recorded in generation-record.json
        rec = json.loads((CANDIDATE_DIR / "supplied-notice/generation-record.json").read_text(encoding="utf-8"))
        self.assertEqual(set(rec["byPgMajor"].keys()), {"15", "16", "17", "18"})
        for pg_key, row in rec["byPgMajor"].items():
            self.assertEqual(row["noticeSha256"], rec["suppliedOriginal"]["sha256"])
            self.assertEqual(row["noticeBytes"], rec["suppliedOriginal"]["bytes"])
            self.assertTrue((CANDIDATE_DIR / row["bindingPath"]).is_file())

    def test_incomplete_or_duplicate_binding_set_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            original = td / "synthetic-notice.txt"
            original.write_bytes(b"synthetic test only\n")
            sha = hashlib.sha256(original.read_bytes()).hexdigest()
            four = self._make_bindings(td, sha)
            # The exact previously accepted PG16-only case and other incomplete
            # sets; an explicit duplicate is not a complete four-PG set either.
            cases = ([four[1]], four[:2], four[:3], [four[0], four[1], four[2], four[2]])
            for i, bindings in enumerate(cases):
                output = td / f"rejected-{i}"
                r = run_cli("--pg", "16", "--original", str(original),
                            *self._binding_args(bindings), "--output-dir", str(output))
                self.assertNotEqual(r.returncode, 0)
                self.assertFalse(output.exists())
                self.assertEqual(r.stdout, "")

    def test_equal_license_text_tie_order_keeps_supplied_notice_sha(self):
        # Reconstruct only projected inputs from the already supplied public
        # NOTICE. This is not a new cargo-about generation or closure claim.
        renderer_spec = importlib.util.spec_from_file_location("notice_renderer_review", CLI_PATH)
        apply_1a = importlib.util.module_from_spec(renderer_spec)
        renderer_spec.loader.exec_module(apply_1a)
        raw = (CANDIDATE_DIR / "supplied-notice/THIRD_PARTY_NOTICES.txt").read_bytes()
        text = raw.decode("utf-8")
        headers = list(re.finditer(r'^([\w.+-]+) (\[\{"name":.*\}\])$', text, re.M))
        self.assertEqual(len(headers), 121)
        rows = []
        for i, match in enumerate(headers):
            end = headers[i+1].start() if i+1<len(headers) else len(text)
            rows.append({"id": match[1], "text": text[match.end()+1:end].rstrip("\n"),
                         "used_by": [{"crate": crate} for crate in json.loads(match[2])]})
        # The two exact blocks found in the supplied original have identical
        # license ID and text but different projected crate sets (1 vs 29).
        a, b = rows[102:104]
        self.assertEqual((a["id"], a["text"]), (b["id"], b["text"]))
        self.assertEqual([len(a["used_by"]), len(b["used_by"])], [1, 29])
        expected = hashlib.sha256(raw).hexdigest()
        self.assertEqual(apply_1a.render_deterministic_notice({"licenses": rows}), raw)
        rows[102], rows[103] = rows[103], rows[102]
        swapped = apply_1a.render_deterministic_notice({"licenses": rows})
        self.assertEqual(swapped, raw)
        self.assertEqual(hashlib.sha256(swapped).hexdigest(), expected)
        # Same projection after reversing all records/used_by and converting
        # to another host's line endings/paths.
        rows.reverse()
        for row in rows:
            row["text"] = row["text"].replace("\n", "\r\n") + "\r\n"
            row["used_by"].reverse()
            for entry in row["used_by"]:
                entry["crate"]["manifest_path"] = "C:\\fixture\\" + entry["crate"]["name"]
        self.assertEqual(apply_1a.render_deterministic_notice({"licenses": rows}), raw)


if __name__ == "__main__":
    unittest.main()
