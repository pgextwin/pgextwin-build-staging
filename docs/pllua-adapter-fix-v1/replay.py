"""Offline diagnostic only. Run with Python -B and two trusted local trees."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

FROZEN = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
ROUTE = "4198a81307a82361fcc017d3f7137afefa3e9edc"
SCRIPTS = Path("scripts/final-private-prep")
SLOT = "pllua|16"


def replay(candidate, historical):
    check = unittest.TestCase()
    for root, revision in [(candidate, FROZEN), (historical, ROUTE)]:
        git = ["git", "-C", str(root)]
        check.assertEqual(subprocess.check_output(git + ["rev-parse", "HEAD"],
                                                 text=True).strip(), revision)
        subprocess.run(git + ["diff", "--quiet", "HEAD", "--", str(SCRIPTS)],
                       check=True)
    subprocess.run(["git", "-C", str(candidate), "diff", "--quiet", "HEAD",
                    "--", "build/extensions/pllua", "metadata/final-private-prep"],
                   check=True)
    plan = json.loads((candidate / "metadata/final-private-prep/slot-plan.json").read_bytes())
    specs = runpy.run_path(str(candidate / SCRIPTS / "host-intake-9.py"))["contract"]()[-1]
    helper = runpy.run_path(str(historical / SCRIPTS / "pllua-build-inputs.py"))
    patch = runpy.run_path(str(historical / SCRIPTS / "apply-pllua-private-local-original.py"))
    slots = [r["slot_key"] for k in ("actions", "otherSlots") for r in plan[k]
             if r["slot_key"].startswith("pllua|")]
    check.assertEqual(slots, [SLOT])
    check.assertEqual(helper["SLOTS"], (SLOT,))
    row = helper["slot_row"]
    with check.assertRaisesRegex(ValueError, "^EXACT_PLLUA_RECIPE_BYTES$"):
        row(plan, specs, SLOT, candidate)
    rel = patch["REL"]
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp)
        shutil.copytree(candidate / rel.parent, copy / rel.parent)
        adapter = copy / rel
        before = adapter.read_bytes()
        after = patch["splice"](before)
        adapter.write_bytes(after)
        check.assertEqual(row(plan, specs, SLOT, copy)["kind"], "BUILD_COMPARE")
        adapter.write_bytes(after[:-1] + bytes([after[-1] ^ 1]))
        with check.assertRaisesRegex(ValueError, "^EXACT_PLLUA_RECIPE_BYTES$"):
            row(plan, specs, SLOT, copy)
        check.assertEqual((candidate / rel).read_bytes(), before)
    print("PG16 EXACT_PLLUA_RECIPE_BYTES -> BUILD_COMPARE, mutation rejected")
    print("PG15/17/18/19 absent. No candidate or approval produced.")


if __name__ == "__main__":
    frozen, route = sys.argv[1:]
    replay(Path(frozen).resolve(), Path(route).resolve())
