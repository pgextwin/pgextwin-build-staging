/*
 * windows-compat.h - force-included MSVC compatibility shim for the
 * pgauditlogtofile candidate. pgextwin addition; no upstream source
 * file is modified. Each item covers a POSIX/GNU surface upstream
 * uses that MSVC + the PostgreSQL Windows headers do not provide:
 *
 *  - __attribute__((unused)) / __attribute__((always_inline)):
 *    dropped (MSVC has no GNU attribute syntax here).
 *  - sleep(seconds): mapped to Win32 Sleep.
 *  - umask / S_I* permission bits: umask is mapped to the MSVC CRT
 *    _umask (declared by <io.h>, included below) and the S_I* bits
 *    to the POSIX octal values upstream passes as the audit file
 *    mode. mode_t itself comes from PostgreSQL's win32_port.h.
 *    On Windows the mode only selects read/write bits via the CRT;
 *    the GUC default 0600 keeps the file owner-writable.
 *  - _PG_init / _PG_fini: upstream logtofile.h declares them plain
 *    before postgres.h, while fmgr.h declares them PGDLLEXPORT;
 *    MSVC rejects that order as C2375. Including postgres.h/fmgr.h
 *    here first makes the dllexport declaration the first one.
 *  - strsep: BSD string tokeniser upstream uses to split the CSV
 *    audit line. The MSVC CRT does not provide it and postgres.exe
 *    only re-exports it from PostgreSQL 18; PG15-17 link failed
 *    with LNK2019. Declared here, implemented in
 *    windows-strsep.c, linked on every major (a local definition
 *    simply shadows the PG18+ postgres.exe re-export).
 *  - ZSTD_createCCtx_advanced: only when the build script proves the
 *    PostgreSQL-bundled libzstd DLL does not export it
 *    (PGAUDITLOGTOFILE_ZSTD_NO_ADVANCED), fall back to
 *    ZSTD_createCCtx(), i.e. zstd's default allocator instead of the
 *    PostgreSQL memory-context allocator. Compression behaviour is
 *    unchanged.
 */
#ifndef PGAUDITLOGTOFILE_WINDOWS_COMPAT_H
#define PGAUDITLOGTOFILE_WINDOWS_COMPAT_H

#if defined(_MSC_VER) && !defined(__attribute__)
#define __attribute__(x)
#endif

#include <io.h> /* declares _umask with CRT linkage */

#ifndef S_IRWXU
#define S_IRWXU 0700
#define S_IRUSR 0400
#define S_IWUSR 0200
#define S_IXUSR 0100
#define S_IRWXG 0070
#define S_IRGRP 0040
#define S_IWGRP 0020
#define S_IXGRP 0010
#define S_IRWXO 0007
#define S_IROTH 0004
#define S_IWOTH 0002
#define S_IXOTH 0001
#endif

#ifdef __cplusplus
extern "C" {
#endif

__declspec(dllimport) void __stdcall Sleep(unsigned long dwMilliseconds);

static __inline unsigned int
pgauditlogtofile_sleep_shim(unsigned int seconds)
{
    Sleep((unsigned long)seconds * 1000UL);
    return 0;
}

#ifdef __cplusplus
}
#endif

#define sleep pgauditlogtofile_sleep_shim
#define umask _umask

#include "postgres.h"
#include "fmgr.h"

extern PGDLLEXPORT void _PG_init(void);
extern PGDLLEXPORT void _PG_fini(void);

/* Same signature PostgreSQL's port.h declares where it declares
 * strsep at all, so this is a compatible redeclaration there. */
extern char *strsep(char **stringp, const char *delim);

#ifdef PGAUDITLOGTOFILE_ZSTD_NO_ADVANCED
#define ZSTD_createCCtx_advanced(customMem) ZSTD_createCCtx()
#endif

#endif /* PGAUDITLOGTOFILE_WINDOWS_COMPAT_H */
