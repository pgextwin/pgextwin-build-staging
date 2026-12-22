/* Standalone pgextwin diagnostic. Not PL/Java, and never loaded in a DB. */
#include "postgres.h"
#include "fmgr.h"
#include "utils/array.h"
#include "utils/typcache.h"
#include "port/atomics.h"
#if PG_VERSION_NUM != 180007
#error Wrong PostgreSQL SDK
#endif
PG_MODULE_MAGIC;
PGDLLEXPORT bool probe_domain(Oid type) { return DomainHasConstraints(type); }
PGDLLEXPORT bits8 *probe_bitmap(ArrayType *a) { return ARR_NULLBITMAP(a); }
PGDLLEXPORT uint64 probe_atomic(volatile pg_atomic_uint64 *p) {return pg_atomic_sub_fetch_u64(p,1);}
PGDLLEXPORT int probe_assert(int a) {return (AssertVariableIsOfTypeMacro(a,int),a);}
#if defined(__STDC_VERSION__) && __STDC_VERSION__ >= 201112L
#pragma message("PLJ_PROBE_C11")
#endif
