import unittest
from summary_probe import LABELS,verify_summary,verify_list
VALUES=["123456","fixture-host","55433","18.7","2026-12-28 00:00:00","2026-12-28 00:00:05","00:00:05","16 MiB","12","1"]
def report(values=VALUES):
    return "STATSINFO Report (host: fixture-host, port: 55433)\n/* Summary */\n"+"\n".join(f"{k:<22}: {v}" for k,v in zip(LABELS,values))+"\n"
class SummaryTests(unittest.TestCase):
    def test_summary_fields(self): self.assertEqual(verify_summary(report(),VALUES),10)
    def test_summary_crlf(self): self.assertEqual(verify_summary(report().replace("\n","\r\n"),VALUES),10)
    def test_blank(self):
        with self.assertRaises(ValueError):verify_summary("",VALUES)
    def test_header_only(self):
        with self.assertRaises(ValueError):verify_summary("STATSINFO Report (host: fixture-host, port: 55433)\n/* Summary */\n",VALUES)
    def test_mismatch(self):
        with self.assertRaises(ValueError):verify_summary(report(),VALUES[:-1]+["2"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):verify_summary(report()+"Total Commits: 12\n",VALUES)
    def test_missing_sql_value(self):
        with self.assertRaises(ValueError):verify_summary(report(),VALUES[:-1]+[None])
    def test_negative(self):
        v=VALUES[:-1]+["-1"]
        with self.assertRaises(ValueError):verify_summary(report(v),v)
    def test_list_scope(self):
        self.assertEqual(verify_list("Snapshot List\n  1  3 localhost 55433\n  2  3 localhost 55433\n",(1,2),3),2)
        with self.assertRaises(ValueError):verify_list("Snapshot List\n  1  3 localhost 55433\n  2  4 localhost 55433\n",(1,2),3)
if __name__=="__main__":unittest.main()
