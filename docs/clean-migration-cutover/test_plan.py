import hashlib
import json
from pathlib import Path
import sys
import unittest

plan = Path(__file__).with_name("plan.json").read_bytes()
data = json.loads(plan)
local = Path(sys.argv.pop()) if len(sys.argv) == 2 and not sys.argv[1].startswith("-") else None


class Migration(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(hashlib.sha256(plan).hexdigest(),
                         "80d9cffef2aba457de7a4fb86131fdee40f962cd5ac9d4e51af963df30b98768")
        self.assertFalse(data["execution_authorized"])
        self.assertEqual((data["ready_inputs"], data["real_ids"]), (2, 0))
        self.assertNotRegex(plan, rb'(?i)secret|variable|token|private.key|password|gh[pousr]_')

    def test_targets(self):
        self.assertEqual([x["current"]["id"] for x in data["targets"]], [1405931353, 1405939279])
        for x, name in zip(data["targets"], ["build", "catalog"]):
            self.assertEqual((x["current"]["name"], x["target"], x["dev"]), (name, name, name+"-dev"))
            self.assertIsNone(x["new_id"])
            self.assertEqual((len(x["steps"]), len(x["rollback"])), (11, 5))
            for step in x["steps"] + x["rollback"]:
                self.assertIs(step["owner_confirmation"], step["action"] not in
                              {"preflight", "verify_old", "record_new_id", "verify_pair"})

    @unittest.skipUnless(local, "local inventory only")
    def test_private(self):
        raw = local.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), data["local_sha256"])
        d = json.loads(raw)
        rows = d["inventory"]
        self.assertEqual(len(rows), 40)
        self.assertEqual(len({r["id"] for r in rows}), 40)
        self.assertEqual(sum(r["archived"] for r in rows), 27)
        self.assertNotRegex(raw, rb'(?i)"(value|encrypted_value|token|password)"|BEGIN .*PRIVATE KEY')
        for name, count in zip(["build", "catalog"], [5, 2]):
            s = d["settings"][name]
            env = s["environment_names_only"]
            self.assertEqual(len(env), count)
            self.assertEqual(set(env), set(s["environments"]["names"]))
            for kind in ["secrets", "variables"]:
                repo = s["actions/"+kind]
                self.assertEqual(set(repo), {"names", "total_count"})
                self.assertEqual(len(repo["names"]), repo["total_count"])
                for key in repo["names"] + [k for e in env.values() for k in e[kind]]:
                    self.assertRegex(key, r"^[A-Z_][A-Z0-9_]*$")


if __name__ == "__main__":
    unittest.main()
