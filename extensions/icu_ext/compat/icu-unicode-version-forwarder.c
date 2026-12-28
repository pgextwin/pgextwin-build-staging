/*
 * icu-unicode-version-forwarder.c - exported icu_unicode_version
 * symbol for the icu_ext candidate (see windows-compat.h in this
 * directory for why the upstream implementation is renamed).
 * pgextwin addition; no upstream source file is modified.
 *
 * Compiled without the force-included rename macro. The definition
 * matches the plain-extern declaration in fmgrprotos.h; the symbol
 * is exported through the linker .def file generated in
 * build-candidate.ps1.
 */
#include "postgres.h"
#include "fmgr.h"

extern Datum icu_ext_icu_unicode_version_impl(PG_FUNCTION_ARGS);

Datum
icu_unicode_version(PG_FUNCTION_ARGS)
{
    return icu_ext_icu_unicode_version_impl(fcinfo);
}
