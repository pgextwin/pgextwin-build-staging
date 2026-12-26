import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

data = json.loads(Path(__file__).with_name("manifest.json").read_text())
rows = data["slots"]


class Adoption(unittest.TestCase):
    def test_partition(self):
        keys = {r["slot"] for r in rows}
        self.assertEqual((len(rows), len(keys), len({r["ordinal"] for r in rows})), (180, 180, 180))
        for name, count in dict(priority=12, notice=83, plpgsql_check=5, q3c=5).items():
            other = set(data["excluded"][name])
            self.assertEqual(len(other), count)
            self.assertFalse(keys & other)
            keys.update(other)
        groups = Counter(r["group"] for r in rows)
        self.assertEqual(groups, data["groups"])
        self.assertEqual(groups, dict(standard=177, core=2, lua=1))
        self.assertEqual(sum(groups.values()), 180)

    def test_snapshot(self):
        fields = ("slot", "ordinal", "pg", "route", "selector", "frozenRecipe", "recipePath")
        snapshot = [[r[k] for k in fields] for r in rows]
        digest = hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()
        self.assertEqual(digest, "6d980a6c1e2fcf9064f9b58047ef8ffd154e6abc693dd9609004eb9806b5335c")
        self.assertEqual(Counter(tuple(r["selector"]["matched"]) for r in rows),
                         {(923,): 72, (925,): 34, (923, 925): 74})
        for r in rows:
            key = r["slot"]
            self.assertEqual(key, r["extension"] + "|" + r["pg"].split(".")[0])
            self.assertFalse(r["adopted"] or r["selector"]["frozen"])
            self.assertTrue(r["owner"] and r["nextAction"])
            missing = r["missing"]
            self.assertTrue(all(v is None for v in missing.values()))
            self.assertTrue({"approval", "allow_pinned_get", "allow_pinned_source_get",
                             "selector_binding", "future_recipe_sha256"} <= missing.keys())
            core = key in ("pg_hint_plan|15", "pg_hint_plan|16")
            lua = key == "pllua|16"
            self.assertEqual(r["group"], "core" if core else "lua" if lua else "standard")
            self.assertEqual("allow_pinned_pg_core_get" in missing, core)
            self.assertEqual("allow_pinned_pllua_lua_get" in missing, lua)
            self.assertEqual(r["staticFailure"], "EXACT_PLLUA_RECIPE_BYTES" if lua else None)


if __name__ == "__main__":
    unittest.main()
