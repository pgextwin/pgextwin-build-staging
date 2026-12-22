#if defined(__STDC_VERSION__) && __STDC_VERSION__ >= 201112L
#pragma message("PLJAVA_ABI_STDC=C11_OR_LATER")
#else
#pragma message("PLJAVA_ABI_STDC=LEGACY")
#endif
#include "postgres.h"
#include "port/atomics.h"
uint64 pljava_pg19_c_probe(volatile pg_atomic_uint64 *p) { return pg_atomic_sub_fetch_u64(p, 1); }
