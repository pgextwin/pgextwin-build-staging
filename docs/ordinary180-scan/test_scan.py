import sys
import unittest
from pathlib import Path

from scan import scan


class Wave(unittest.TestCase):
    def test_historical(self):
        results = scan(old, slots, header)
        self.assertEqual(results['missing_module'], [s for s in slots if s.startswith('anon|')])
        self.assertEqual({s.split('|')[0] for s in results['unapplied_patch']},
                         {'pg_background', 'pgsentinel'})
        self.assertEqual(len(results['unapplied_patch']), 9)
        self.assertEqual(results['unsupported_major'], ['pgsentinel|15'])
        self.assertEqual(len(results['autocrlf']), 58)
        self.assertTrue({'pg_bulkload|18', *(f'ip4r|{i}' for i in range(15, 20))}
                        <= set(results['autocrlf']))
        self.assertEqual(results['pin'], [])

    def test_current(self):
        self.assertFalse(any(scan(current, slots, header).values()))

    def test_header_conversion(self):
        self.assertEqual(scan(current, slots, header.replace(b'\n', b'\r\n'))['pin'],
                         ['pg_bulkload|18'])

    def test_check_only(self):
        from unittest.mock import patch
        read = Path.read_text

        def check_only(path):
            text = read(path)
            if path == current / 'extensions/pg_background/adapter.ps1':
                return text.replace(' apply $patch', ' apply --check $patch')
            return text

        with patch.object(Path, 'read_text', check_only):
            self.assertEqual(scan(current, slots, header)['unapplied_patch'],
                             [s for s in slots if s.startswith('pg_background|')])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            scan(current, slots[:-1] + slots[:1], header)


if __name__ == '__main__':
    old, current, keys, source = map(Path, sys.argv[1:])
    slots = keys.read_text().splitlines()
    header = source.read_bytes()
    unittest.main(argv=sys.argv[:1])
