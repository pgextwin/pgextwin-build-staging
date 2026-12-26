import copy
import json
import unittest
from pathlib import Path

import binding

HERE = Path(__file__).parent
RAW = (HERE / 'manifest.json').read_bytes()
ROWS = json.loads(RAW)


class Snapshot(unittest.TestCase):
    def test_public_snapshot(self):
        self.assertEqual(binding.sha(RAW),
                         'c7e01dcb17640229d59ac81d68e0ceae9218b73ed811fa51de42a7b7418d0e32')
        self.assertEqual(len(ROWS), 83)
        self.assertEqual(len({r['slot'] for r in ROWS}), 83)
        summary = binding.check(ROWS, json.loads(RAW))
        self.assertEqual(summary, json.loads((HERE / 'summary.json').read_bytes()))
        self.assertEqual((summary['files'], summary['notices']), (2484, 397))
        self.assertEqual(set(summary['formalEvidence'].values()), {0})
        for row in ROWS:
            for key in summary['inputs']:
                self.assertRegex(row[key], '^[0-9a-f]{64}$')

    def test_reject_changes(self):
        for key in ROWS[0]:
            with self.subTest(key=key):
                altered = copy.deepcopy(ROWS)
                altered[0][key] = '0' * 64
                with self.assertRaises(ValueError):
                    binding.check(altered, ROWS)
        for altered in (ROWS[:-1], ROWS + ROWS[:1], ROWS[:-1] + ROWS[:1]):
            with self.assertRaises(ValueError):
                binding.check(altered, ROWS)


if __name__ == '__main__':
    unittest.main()
