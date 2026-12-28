/*
 * windows-compat.h - force-included MSVC compatibility shim for the
 * icu_ext candidate. pgextwin addition; no upstream source file is
 * modified.
 *
 * PostgreSQL 18's fmgrprotos.h declares icu_unicode_version()
 * (a core SQL function name that icu_ext also provides) as a plain
 * extern, while PG_FUNCTION_INFO_V1 declares it PGDLLEXPORT
 * (__declspec(dllexport) on Windows). MSVC rejects that as
 * C2375 "redefinition; different linkage". Defining PGDLLEXPORT
 * empty before postgres.h makes both declarations plain extern;
 * the DLL exports are supplied by the linker .def file generated
 * in build-candidate.ps1, so nothing is lost.
 */
#ifndef ICU_EXT_WINDOWS_COMPAT_H
#define ICU_EXT_WINDOWS_COMPAT_H

#define PGDLLEXPORT

#endif /* ICU_EXT_WINDOWS_COMPAT_H */
