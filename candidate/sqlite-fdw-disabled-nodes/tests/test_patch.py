import pathlib, re, unittest
p = pathlib.Path(__file__).resolve().parents[3] / "extensions/sqlite_fdw/patches/pg18-api.patch"
text = p.read_text()
added = [l for l in text.splitlines() if l.startswith("+") and not l.startswith("+++")]
class T(unittest.TestCase):
    def test_no_width_as_disabled_nodes(self):
        bad = [l for l in added if re.search(r"(reltarget->width|^\+\s+width,)", l)]
        self.assertEqual(bad, [])
    def test_seven_zero_args(self):
        zeros = [l for l in added if re.match(r"\+\s+0,\s*$", l)]
        # 7 corrected create_foreignscan/join_path sites + 1 pre-existing cost_sort 0
        self.assertEqual(len(zeros), 8)
if __name__ == "__main__":
    unittest.main()
