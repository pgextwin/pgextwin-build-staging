/*
 * windows-compat.h - force-included MSVC compatibility shim for the
 * icu_ext candidate. pgextwin addition; no upstream source file is
 * modified.
 *
 * PostgreSQL 18's fmgrprotos.h declares icu_unicode_version()
 * (a core SQL function name that icu_ext also provides) as a plain
 * extern, while PG_FUNCTION_INFO_V1 declares it PGDLLEXPORT
 * (__declspec(dllexport) on Windows, defined unconditionally in
 * port/win32.h). MSVC rejects that as C2375 "redefinition;
 * different linkage".
 *
 * Renaming the upstream implementation symbol in the upstream
 * translation units avoids the clash: the fmgrprotos declaration
 * and the upstream definition are renamed consistently, while
 * PG_FUNCTION_INFO_V1's pg_finfo_icu_unicode_version (token
 * pasting, not macro-expanded) keeps its name. The exported
 * icu_unicode_version symbol that CREATE EXTENSION looks up is
 * provided by icu-unicode-version-forwarder.c, which forwards to
 * the renamed implementation.
 */
#ifndef ICU_EXT_WINDOWS_COMPAT_H
#define ICU_EXT_WINDOWS_COMPAT_H

#define icu_unicode_version icu_ext_icu_unicode_version_impl

#endif /* ICU_EXT_WINDOWS_COMPAT_H */
