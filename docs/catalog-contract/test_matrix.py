"""Offline comparison. Pass normalized JSON on stdin or run with --test.

Input keys build and preview each contain [name, major] pairs.
excluded contains names. No records or identifiers are printed.
"""
import json
import sys
import unittest


def compare(build, preview, excluded):
    def slots(rows):
        pairs = {(name, major) for name, major in rows}
        if len(rows) != len(pairs) or len(pairs) != 296:
            raise ValueError("slot count or duplication")
        return pairs

    baseline = slots(build)
    if baseline != slots(preview):
        raise ValueError("different slots")
    names = {name for name, major in baseline}
    if len(names) != 63:
        raise ValueError("extension count")
    if len(excluded) != 29 or len(set(excluded)) != 29 or names.intersection(excluded):
        raise ValueError("exclusion count or overlap")


class Replay(unittest.TestCase):
    def test_comparison(self):
        rows = [[str(i), major] for i in range(63)
                for major in range(15, 20 if i < 44 else 19)]
        other = [f"x{i}" for i in range(29)]
        compare(rows, rows[::-1], other)
        for candidate, excluded in [
            (rows[:-1] + [rows[0]], other),
            (rows[:-1] + [["62", 19]], other),
            (rows, other[:-1] + ["0"]),
            (rows, other[:-1] + [other[0]]),
        ]:
            with self.assertRaises(ValueError):
                compare(rows, candidate, excluded)


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        unittest.main(argv=sys.argv[:1])
    else:
        compare(**json.load(sys.stdin))
        print("Matched 63 extensions, 296 slots and 29 disjoint exclusions")
