"""Offline snapshot checks and a fail-closed declared-port prototype."""
import json
import re
import unittest
from pathlib import Path

M = json.loads(Path(__file__).with_name("manifest.json").read_text())


def select_port(declared):
    if type(declared) is not int or not 1024 <= declared < 49152:
        raise ValueError("invalid declared test port")
    return declared


class Review(unittest.TestCase):
    def test_policy(self):
        for port in (1024, 15432, 49151):
            self.assertEqual(select_port(port), port)
        for port in (None, True, "15432", 15432.0, -1, 0, 1023, 65536):
            self.assertRaises(ValueError, select_port, port)
        for port in range(49152, 65536):
            self.assertRaises(ValueError, select_port, port)

    def test_builds(self):
        self.assertEqual(len(M["sources"]), 6)
        for sha in M["sources"].values():
            self.assertTrue(re.fullmatch("[0-9a-f]{40}", sha))
        expected = {"build": (6, 0, 2), "pgextwin-build-staging": (6, 0, 2),
                    "private-prep": (6, 5, 2), "build-clean-candidate": (5, 5, 1)}
        self.assertEqual(set(M["builds"]), set(expected))
        for name, (rows, safe, installers) in expected.items():
            b = M["builds"][name]
            self.assertEqual(b["ports"], {str(i): 15432 if safe and i >= 15 else 55432
                                          for i in range(20 - rows, 20)})
            self.assertEqual(b["safe"], safe)
            self.assertEqual(list(b["installers"].values()), [bool(safe)] * installers)
            self.assertEqual(b["hooks"], 63 if safe else 53)
            self.assertEqual(b["local"], dict.fromkeys(
                ["pg_variables", "pg_store_plans", "pg_qualstats"], "reject" if safe else "remap"))

    def test_ports(self):
        scripts = M["tests"]
        self.assertEqual(len(scripts), 18)
        for name, row in scripts.items():
            self.assertTrue(name.startswith("issue112") and name.endswith(".ps1"))
            self.assertIs(row["guard"], False)
            self.assertEqual(row["safe"], sum(1024 <= p < 49152 for p in row["ports"]))
        ports = [p for row in scripts.values() for p in row["ports"]]
        self.assertEqual(len(ports), 19)
        self.assertEqual([p for p in ports if p < 49152], [15449])
        other = M["otherPorts"]
        self.assertEqual(other["q3c-rehearsal.json"]["ports"], [55432]*5)
        self.assertEqual(other["edb-installer-503-canary.yml"]["ports"], [55432])
        self.assertEqual(other["frozenDiagnostic"]["guards"], 5)
        self.assertEqual(other["cli"], {"trees": 3, "selectors": 0})
        self.assertEqual(len(M["builds"]) + len(scripts) + len(other), M["portChecks"])
        self.assertEqual(M["portChecks"], 26)

    def test_cli(self):
        c = M["cli"]
        self.assertEqual(c["order"], ["catalog", "pgextwin-catalog-staging", "private-prep"])
        self.assertEqual(c["discovery"], ["release-latest", "fixed", "fixed"])
        self.assertEqual(c["sourceEndpoint"], "https://pgextwin.github.io/catalog/feed/v1/current.json")
        self.assertEqual(c["verbs"], dict(list=["v4-or-directory", "v1", "v1"],
                         download=["v4", "v1", "v1"], verify=["report-or-external", "offline", "offline"],
                         install=["absent", "absent", "opt-in-plan"]))
        self.assertEqual(c["defaultCounts"], [3]*3)
        self.assertEqual(c["parity"], {"present": [False]*3, "candidate": 678})
        self.assertEqual(c["clean"], dict(commits=0, record=1186, feedUrl=None, cliReleaseUrl=None))
        self.assertEqual(M["cliChecks"], len(c["verbs"]) + 3)
        self.assertEqual(M["portChecks"] + M["cliChecks"], M["checked"])
        self.assertEqual((M["checked"], M["total"], M["production"]), (33, 33, [5, 296]))


if __name__ == "__main__":
    unittest.main()
