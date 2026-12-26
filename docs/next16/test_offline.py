import hashlib
import json
from pathlib import Path
import unittest


class Inputs(unittest.TestCase):
    def test_partition_and_inputs(self):
        m = json.loads(Path(__file__).with_name("manifest.json").read_text())
        p = m["partition"]
        self.assertEqual(hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest(),
                         "074e8de6463d1a552a7c0422aef8095bfb9a76134741dcb384a0f6e7f8d8c620")
        blocked = {k for k, v in p.items() if v[1] == "blocked"}
        produced = {f"plpgsql_check|{i}" for i in range(15, 20)}
        rows = m["slots"]
        names = ["q3c", "rum", "pg_partman", "pg_bigm"]
        expected = [f"{n}|{i}" for n in names for i in range(15, 16 if n == "pg_bigm" else 20)]
        self.assertEqual([r["slot"] for r in rows], expected)
        self.assertEqual((len(p), len(blocked), len(produced), len(set(expected))), (296, 275, 5, 16))
        self.assertFalse(set(expected) & (blocked | produced))
        self.assertEqual(set(expected), set(p) - blocked - produced)
        self.assertEqual(len({r["key"] for r in rows}), 16)
        self.assertEqual([m["ready"], m["production"], m["dispatch"]], [16, 5, 0])
        for r in rows:
            n, j = r["recipe"], r["pg"]
            a = m["recipes"][n]
            self.assertEqual(r["slot"], f"{n}|{j}")
            self.assertEqual(p[r["slot"]], ["q3c" if n == "q3c" else "remaining", "pass", r["key"]])
            self.assertEqual((r["wave"], a["wave"]), (names.index(n)+1,)*2)
            self.assertEqual(a["scopeHold"], any(f"{n}|{i}" in blocked for i in a["matrix"]))
            self.assertIn(j, a["matrix"])
            self.assertIn(a["config"], a["blobs"])
            stem = f"{n}-{a['source']['ref']}-pg{j}-windows-x64"
            for field, suffix in zip(("zip", "sidecar", "sbom"), (".zip", ".zip.sha256", ".spdx.json")):
                self.assertEqual(r[field], stem + suffix)
            self.assertTrue(r["capture"] and all(x is None for x in r["capture"].values()))
            if n == "q3c":
                self.assertEqual(a["license"], "GPL-2.0-or-later")
                self.assertIn("sourceZipSHA256", r["capture"])
                self.assertEqual([f["targets"] for f in a["files"] if f["destination"] ==
                                  "SOURCES/q3c-2.0.6-corresponding-source.zip"], [["zip"]])


if __name__ == "__main__":
    unittest.main()
