/* pgextwin Windows candidate shim: MSVC has no <unistd.h>.
 * Upstream pgextwlist.c/utils.c include it only for access()/F_OK/R_OK/X_OK;
 * stat()/S_ISDIR come from <sys/stat.h> and fileno() from <stdio.h>.
 * This header is added via an extra include directory; no upstream
 * source file is modified. */
#ifndef PGEXTWIN_COMPAT_UNISTD_H
#define PGEXTWIN_COMPAT_UNISTD_H
#include <io.h>
#include <sys/stat.h>
#ifndef F_OK
#define F_OK 0
#endif
#ifndef R_OK
#define R_OK 4
#endif
#ifndef W_OK
#define W_OK 2
#endif
#ifndef X_OK
#define X_OK 0
#endif
#ifndef S_ISDIR
#define S_ISDIR(m) (((m) & _S_IFMT) == _S_IFDIR)
#endif
#endif
