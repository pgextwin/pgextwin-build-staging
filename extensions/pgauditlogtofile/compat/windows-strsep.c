/*
 * windows-strsep.c - strsep implementation for the pgauditlogtofile
 * candidate. pgextwin addition; no upstream source file is modified.
 *
 * Upstream splits the CSV audit line with the BSD strsep(). The
 * MSVC CRT has no strsep and postgres.exe only re-exports it from
 * PostgreSQL 18 (PG15-17 candidate links failed with LNK2019
 * unresolved external symbol strsep). This is the standard BSD
 * semantics: return the next token, NUL-terminate it in place, and
 * advance *stringp past the delimiter, or set it to NULL at the
 * end of the string. Empty fields yield empty tokens, which is
 * exactly why upstream uses strsep instead of strtok.
 */
#include <stddef.h>
#include <string.h>

char *
strsep(char **stringp, const char *delim)
{
    char *start;
    char *p;

    if (stringp == NULL || *stringp == NULL)
        return NULL;

    start = *stringp;
    p = start;
    while (*p != '\0' && strchr(delim, *p) == NULL)
        p++;

    if (*p == '\0') {
        *stringp = NULL;
    } else {
        *p = '\0';
        *stringp = p + 1;
    }
    return start;
}
