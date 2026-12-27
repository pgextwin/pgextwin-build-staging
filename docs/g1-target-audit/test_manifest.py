import hashlib
import json
import unittest
from pathlib import Path

data = json.loads(Path(__file__).with_name("manifest.json").read_text())


class Audit(unittest.TestCase):
    def test_exclusions(self):
        archives = data["public_archived_no_action"]
        digest = hashlib.sha256(json.dumps(archives, sort_keys=True).encode())
        self.assertEqual(digest.hexdigest(), "837b2790c81719836adaefcddbb4b775ff5bb19b351eb30ef80ae91437102695")
        self.assertEqual((data["owner"], data["verified"], data["executed"]), ("pgextwin", 2, 0))

    def test_interruption(self):
        state = {int(k): v for k, v in data["initial"].items()}
        expected = []
        for name, old, new, visibility in [
            ("build", 1405931353, 1512723678, "public"),
            ("catalog", 1405939279, 1512723737, "private"),
        ]:
            self.assertEqual(state[old], [name, "public"])
            self.assertEqual(state[new], [name + "-clean-candidate", visibility])
            expected.extend([[old, name + "-dev", "public"],
                             [old, name + "-dev", "private"], [new, name, visibility]])
            if visibility == "private":
                expected.append([new, name, "public"])
        self.assertEqual(len(state), 4)
        self.assertEqual(data["steps"], expected)
        initial = state.copy()
        undo = []
        for key, *target in expected:
            undo.insert(0, (key, state[key]))
            state[key] = target
            restored = state.copy()
            for repo, previous in undo:
                self.assertEqual(len({v[0] for v in restored.values()}), 4)
                restored[repo] = previous
            self.assertEqual(restored, initial)


if __name__ == "__main__":
    unittest.main()
