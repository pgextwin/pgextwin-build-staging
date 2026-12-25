/* Non-executable interface/link fixture for the RUM PG16.16 preflight.
 * This is not rum.dll, not a PostgreSQL extension and must never be loaded
 * or invoked. Compile/link against the actual same-version SDK only.
 */
#include "postgres.h"
#include "access/genam.h"
#include "access/tableam.h"
#include "utils/snapmgr.h"
#include "access/htup_details.h"
#include "access/relscan.h"
#include "access/skey.h"
#include "catalog/dependency.h"
#include "catalog/pg_am.h"
#include "catalog/pg_language.h"
#include "catalog/pg_namespace.h"
#include "catalog/pg_operator.h"
#include "catalog/pg_opfamily.h"
#include "catalog/pg_proc.h"
#include "catalog/pg_type.h"
#include "commands/extension.h"
#include "fmgr.h"
#include "pgstat.h"
#include "tsearch/ts_type.h"
#include "utils/builtins.h"
#include "utils/float.h"
#include "utils/fmgroids.h"
#include "utils/lsyscache.h"
#include "utils/rel.h"
#include "utils/relcache.h"
#include "utils/syscache.h"
#include "utils/typcache.h"

#if PG_VERSION_NUM != 160016
#error unexpected SDK PG_VERSION_NUM
#endif
#if !defined(_WIN64)
#error expected Windows x64 compiler target
#endif

/* Uncalled exported function so MSVC cannot eliminate interface references
 * during link. Inputs would require a real server context; no execution here. */
__declspec(dllexport) Datum
pgextwin_rum_abi_link_only(IndexScanDesc scan, HeapTuple tuple, TupleDesc td,
                         Datum input, Oid typeid)
{
    ScanKey key = &scan->orderByData[0];
    Relation index = scan->indexRelation;
    Oid ext = get_extension_oid("rum", true);
    Oid owner = getExtensionOfObject(TypeRelationId, typeid);
    int nargs;
    Oid *args = NULL;
    Oid rettype = get_func_signature(key->sk_func.fn_oid, &args, &nargs);
    Oid op = get_opfamily_member(index->rd_opfamily[0], index->rd_opcintype[0],
                                 key->sk_subtype, key->sk_strategy);
    Oid family = get_op_opfamily_sortfamily(op, index->rd_opfamily[0]);
    Oid opcode = get_opcode(op);
    char *name = get_opname(op);
    List *pred = RelationGetIndexPredicate(index);
    List *expr = RelationGetIndexExpressions(index);
    HeapTuple cache = SearchSysCache1(PROCOID, ObjectIdGetDatum(opcode));
    TupleDesc desc = lookup_rowtype_tupdesc(typeid,-1);
    bool nullarg = false;
    Datum attr = heap_getattr(tuple, 1, td, &nullarg);
    Datum value = SysCacheGetAttr(PROCOID, cache, Anum_pg_proc_prosrc, &nullarg);
    char *src = TextDatumGetCString(value);
    TSQuery q = DatumGetTSQuery(input);
    HeapTupleHeader header = DatumGetHeapTupleHeader(input);
    void *mem = palloc(8);
    volatile int metadata = (int)(ext + owner + rettype + family + F_GIN_CMP_TSLEXEME);
    volatile int counts = index->rd_index->indnkeyatts + nargs + desc->natts +
                          q->size + HeapTupleHeaderGetDatumLength(header);
    volatile bool flags = (pred != NIL || expr != NIL ||
                           (key->sk_flags & SK_ORDER_BY) != 0 ||
                           TupleDescAttr(desc,0)->attisdropped ||
                           ((Form_pg_proc) GETSTRUCT(cache))->proisstrict);
    /* Probe-only PG16 heap interfaces used by the multi-key path. */
    TupleTableSlot *slot = table_slot_create(scan->heapRelation, NULL);
    IndexFetchTableData *fetch = table_index_fetch_begin(scan->heapRelation);
    ItemPointerData tid = scan->xs_heaptid;
    bool again = false;
    if (IsMVCCSnapshot(scan->xs_snapshot) &&
        table_index_fetch_tuple(fetch, &tid, scan->xs_snapshot, slot, &again, NULL))
        attr = slot_getattr(slot, 1, &nullarg);
    table_index_fetch_end(fetch);
    ExecDropSingleTupleTableSlot(slot);
    scan->xs_recheck = true;
    scan->xs_recheckorderby = true;
    scan->xs_orderbyvals[0] = Float4GetDatum(-get_float4_infinity());
    scan->xs_orderbynulls[0] = false;
    ReleaseTupleDesc(desc);
    ReleaseSysCache(cache);
    pfree(mem);
    pfree(args);
    pfree(name);
    pfree(src);
    return (metadata || counts || flags) ?
           Float8GetDatum(-get_float8_infinity()) : attr;
}
