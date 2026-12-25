import unittest
import struct
# The future runtime harness imports rank_contract; static review runs these
# pure synthetic fixtures against the exact local source bytes.
from rank_contract import compare_rank_window, compare_explicit_order, verify_index_order_plan, verify_oracle_plan

def row(i,*xs): return {"id":i,"rankHex":list(xs)}
def f4(x): return struct.pack(">f",x).hex()
def f8(x): return struct.pack(">d",x).hex()
def node(kind,**kw): return {"Node Type":kind,**kw}

class RankTests(unittest.TestCase):
    def test_tie_reorder_legal(self):
        o=[row(1,f4(1)),row(2,f4(1)),row(3,f4(2))]
        self.assertTrue(compare_rank_window([o[1],o[0],o[2]],o,["float4"])["exactRankAndWindowMembership"])
    def test_cross_rank_reorder_rejected(self):
        o=[row(1,f4(1)),row(2,f4(2))]
        with self.assertRaises(ValueError):compare_rank_window(list(reversed(o)),o,["float4"])
    def test_partial_tie_top_k(self):
        o=[row(1,f4(1)),row(2,f4(1)),row(3,f4(2))]
        self.assertEqual(compare_rank_window([o[1]],o,["float4"],0,1)["partialTieBoundaryGroups"],1)
    def test_wrong_top_k_rejected(self):
        o=[row(1,f4(1)),row(2,f4(1)),row(3,f4(2))]
        with self.assertRaises(ValueError):compare_rank_window([o[2]],o,["float4"],0,1)
    def test_offset_boundary(self):
        o=[row(1,f4(1)),row(2,f4(1)),row(3,f4(2)),row(4,f4(2)),row(5,f4(3))]
        self.assertEqual(compare_rank_window([o[0],o[3]],o,["float4"],1,2)["partialTieBoundaryGroups"],2)
    def test_duplicate_id_rejected(self):
        o=[row(1,f4(1)),row(2,f4(1))]
        with self.assertRaises(ValueError):compare_rank_window([o[0],o[0]],o,["float4"])
    def test_missing_id_rejected(self):
        o=[row(1,f4(1)),row(2,f4(2))]
        with self.assertRaises(ValueError):compare_rank_window([o[0]],o,["float4"])
    def test_bit_mismatch_rejected(self):
        o=[row(1,f4(0))]
        with self.assertRaises(ValueError):compare_rank_window([row(1,f4(-0.0))],o,["float4"])
    def test_multi_key_float_mix(self):
        o=[row(1,f4(1),f8(1)),row(2,f4(1),f8(2)),row(3,f4(2),f8(0))]
        self.assertEqual(compare_rank_window(o,o,["float4","float8"])["rankGroups"],3)
        with self.assertRaises(ValueError):compare_rank_window([o[1],o[0],o[2]],o,["float4","float8"])
    def test_null_nan_infinity_and_zero(self):
        o=[row(1,f4(float("-inf"))),row(2,f4(-0.0)),row(3,f4(0.0)),row(4,f4(float("inf"))),row(5,f4(float("nan"))),row(6,None)]
        self.assertTrue(compare_rank_window([o[0],o[2],o[1],*o[3:]],o,["float4"])["exactRankAndWindowMembership"])
    def test_zero_limit(self):
        self.assertTrue(compare_rank_window([], [row(1,f4(1))],["float4"],0,0)["zeroWindowEqualityOnly"])
    def test_explicit_suffix_tie_sequence(self):
        o=[row(1,f4(1)),row(2,f4(1))]
        with self.assertRaises(ValueError):compare_explicit_order([o[1],o[0]],o,["float4"])
    def test_malformed_hex(self):
        with self.assertRaises(ValueError):compare_rank_window([row(1,"0000")],[row(1,f4(0))],["float4"])

class PlanTests(unittest.TestCase):
    def idx(self,loops=1,order=None):
        return node("Index Scan", **{"Relation Name":"docs","Index Name":"rum_norm_idx","Actual Loops":loops,"Order By":order or ["(a <=> q)"]})
    def test_true_ordered_index(self):
        self.assertTrue(verify_index_order_plan(node("Limit",Plans=[self.idx()]),"docs","rum_norm_idx",["(a <=> q)"])["actualOrderedIndex"])
    def test_full_sort_rescue_rejected(self):
        with self.assertRaises(ValueError):verify_index_order_plan(node("Sort",Plans=[self.idx()]),"docs","rum_norm_idx",["(a <=> q)"])
    def test_no_order_in_index_rejected(self):
        i=self.idx()
        i.pop("Order By")
        with self.assertRaises(ValueError):verify_index_order_plan(i,"docs","rum_norm_idx",["(a <=> q)"])
    def test_missing_second_order_key(self):
        with self.assertRaises(ValueError):verify_index_order_plan(self.idx(),"docs","rum_norm_idx",["(a <=> q)","(b <=> r)"])
    def test_no_actual_loop(self):
        with self.assertRaises(ValueError):verify_index_order_plan(self.idx(0),"docs","rum_norm_idx",["(a <=> q)"])
    def test_lateral_four_loops(self):
        with self.assertRaises(ValueError):verify_index_order_plan(self.idx(3),"docs","rum_norm_idx",["(a <=> q)"],4)
        self.assertEqual(verify_index_order_plan(self.idx(4),"docs","rum_norm_idx",["(a <=> q)"],4)["loops"],4)
    def test_incremental_suffix_verified(self):
        p=node("Incremental Sort",**{"Presorted Key":["(a <=> q)"],"Sort Key":["(a <=> q)","id"],"Plans":[self.idx()]})
        self.assertTrue(verify_index_order_plan(p,"docs","rum_norm_idx",["(a <=> q)"],allow_suffix_incremental_sort=True)["actualOrderedIndex"])
        with self.assertRaises(ValueError):verify_index_order_plan(p,"docs","rum_norm_idx",["(a <=> q)"])
    def test_oracle_exact_sort(self):
        seq=node("Seq Scan",**{"Relation Name":"docs","Actual Loops":1})
        sort=node("Sort",**{"Sort Key":["(a <=> q)"],"Actual Loops":1,"Plans":[seq]})
        self.assertTrue(verify_oracle_plan(sort,"docs",["(a <=> q)"])["actualSeqScanAndExactSort"])
        with self.assertRaises(ValueError):verify_oracle_plan(seq,"docs",["(a <=> q)"])

if __name__ == "__main__":
    unittest.main()
