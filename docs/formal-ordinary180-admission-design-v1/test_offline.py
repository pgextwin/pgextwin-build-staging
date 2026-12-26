import sys
import unittest
from pathlib import Path
from prototype import DESIGN, S, load, run


class Offline(unittest.TestCase):
    def test_roster(self):
        root, history, inputs = paths
        groups = DESIGN['groups']
        slots = [s for g in groups for s in g['slots']]
        self.assertEqual((len(groups), len({g['extension'] for g in groups}),
                          len(slots), len(set(slots))), (41, 40, 180, 180))
        sets = []
        for n in (923, 925):
            q = load(history / str(n) / S / 'seq1-same-run-intake.py')
            selected = {s for g in groups if n in g['selectors'] for s in g['slots']}
            self.assertEqual(selected, set(slots).intersection(q.SAME_RUN_SLOTS))
            sets.append(selected)
        a, b = sets
        self.assertEqual((len(a), len(b), len(a & b), len(a | b)), (146, 108, 74, 180))
        f = load(root / S / 'prepare-seq1-dispatch.py')
        wave = load(root / S / 'slot_wave.py')
        plan = f.w.fixed_plan()
        for s in slots:
            with self.assertRaisesRegex(ValueError, 'FIXED_FIRST_TEN_SLOT'):
                f.row_plan(s)
            with self.assertRaisesRegex(ValueError, 'missing reviewed independent'):
                wave.eligible(plan, f.q, s)
        results = list(run(*paths))
        self.assertEqual([x['slot'] for x in results], slots)
        self.assertEqual([(x['slot'], x['failure']) for x in results if not x['frame']],
                         [('pllua|16', 'EXACT_PLLUA_RECIPE_BYTES')])
        for x in results:
            self.assertFalse(x['fabricated'])
            self.assertTrue(all(v is None for v in x['operator'].values()))
            frame = x['frame'] or x['unboundReplayOnly']
            self.assertEqual(frame['slot_key'], x['slot'])
            self.assertIsNone(frame['live_preflight_record'])
            if not x['frame']:
                self.assertEqual(x['adapterSha256'],
                                 'd3af9793b13d1026dcc0c7062ebae14112e1e8806ecaff485b248f53c67524a4')


if __name__ == '__main__':
    paths = [Path(p).resolve() for p in sys.argv[1:]]
    unittest.main(argv=sys.argv[:1])
