"""Offline fixtures. No repository history, release assets or scanner required."""

import io
import unittest
import zipfile

from prepare_components import CURRENT, README, digest, prepare


def archive(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in entries.items():
            z.writestr(name, data)
    return buf.getvalue()


def members(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {name: z.read(name) for name in z.namelist()}


def difference(name, before, after):
    return dict(member=name, observedSha256=digest(before), retainedSha256=digest(after))


class PrepareComponents(unittest.TestCase):
    def test_no_difference_preserves_zip(self):
        data = archive({"LICENSE": b"same"})
        self.assertEqual(prepare(data, data, []), (data, "unchanged", []))

    def test_two_line_endings_count_as_one_slot(self):
        names = ["UPSTREAM-CHANGELOG.md", "UPSTREAM-README.md"]
        before = dict.fromkeys(names, b"one\ntwo\n")
        after = dict.fromkeys(names, b"one\r\ntwo\n")
        rows = [difference(n, before[n], after[n]) for n in names]
        data, kind, crlf = prepare(archive(before), archive(after), rows)
        self.assertEqual((kind, crlf), ("crlf_only", names))
        self.assertEqual(members(data), after)

    def test_readme_content_preserved_verbatim(self):
        current, old = b"current license guidance\n", b"prior version\r\n"
        data, kind, crlf = prepare(archive({README: current}), archive({README: old}),
                                   [difference(README, current, old)])
        self.assertEqual((kind, crlf), ("readme_only", []))
        self.assertEqual(members(data), {CURRENT: current, README: old})

    def test_both_preserves_native_delta_metadata_and_binary(self):
        upstream = "UPSTREAM-README.md"
        keep = {"lib/demo.dll": b"\x00\xff", "LICENSE": b"license", "NOTICE": b"delta",
                "PACKAGE-INFO.json": b"{}"}
        before = {README: b"new", upstream: b"hello\n"}
        after = {README: b"old", upstream: b"hello\r\n"}
        data, kind, crlf = prepare(archive({**keep, **before}), archive({**after, "NOTICE": b"stale"}),
                                   [difference(n, before[n], after[n]) for n in before])
        self.assertEqual((kind, crlf), ("both", [upstream]))
        self.assertEqual(members(data), {**keep, **after, CURRENT: before[README]})

    def test_substantive_upstream_change_is_not_crlf(self):
        n = "UPSTREAM-README.md"
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            prepare(archive({n: b"a\n"}), archive({n: b"a \r\n"}), [difference(n, b"a\n", b"a \r\n")])

    def test_either_member_drift_stops_substitution(self):
        for a, b in [(b"other", b"old"), (b"new", b"other")]:
            with self.subTest(a=a, b=b), self.assertRaisesRegex(ValueError, "#815"):
                prepare(archive({README: a}), archive({README: b}), [difference(README, b"new", b"old")])

    def test_existing_current_document_is_never_overwritten(self):
        with self.assertRaisesRegex(ValueError, "Already present"):
            prepare(archive({README: b"new", CURRENT: b"separate"}), archive({README: b"old"}),
                    [difference(README, b"new", b"old")])


if __name__ == "__main__":
    unittest.main()
