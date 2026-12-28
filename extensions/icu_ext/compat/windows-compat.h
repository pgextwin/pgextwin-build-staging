/*
 * windows-compat.h - force-included MSVC compatibility shim for the
 * icu_ext candidate. pgextwin addition; no upstream source file is
 * modified.
 *
 * PostgreSQL 18's fmgrprotos.h declares icu_unicode_version()
 * (a core SQL function name that icu_ext also provides) as a plain
 * extern, while PG_FUNCTION_INFO_V1 declares it PGDLLEXPORT
 * (__declspec(dllexport) on Windows, defined unconditionally in
 * port/win32.h). With the plain declaration seen first, MSVC
 * rejects the dllexport redeclaration as C2375 "redefinition;
 * different linkage".
 *
 * Declaring the function PGDLLEXPORT first (here, before any
 * upstream header pulls in fmgrprotos.h) makes the later plain
 * declaration inherit the dllexport linkage instead of clashing
 * with it.
 */
#ifndef ICU_EXT_WINDOWS_COMPAT_H
#define ICU_EXT_WINDOWS_COMPAT_H

#include "postgres.h"
#include "fmgr.h"

extern PGDLLEXPORT Datum icu_unicode_version(PG_FUNCTION_ARGS);

#endif /* ICU_EXT_WINDOWS_COMPAT_H */
