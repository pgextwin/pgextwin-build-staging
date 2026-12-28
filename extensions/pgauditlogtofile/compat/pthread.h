/*
 * pthread.h - minimal Win32 shim for the pgauditlogtofile candidate.
 *
 * Upstream pgauditlogtofile uses exactly four pthread entry points,
 * all for the experimental auto-close thread:
 * pthread_create / pthread_attr_init / pthread_attr_setdetachstate /
 * pthread_exit, plus the pthread_t / pthread_attr_t types.
 * MSVC has no pthread.h, so this header (with windows-pthread.c,
 * implemented over CreateThread) supplies just that surface. It is a
 * pgextwin addition; no upstream source file is modified.
 */
#ifndef PGAUDITLOGTOFILE_WINDOWS_PTHREAD_H
#define PGAUDITLOGTOFILE_WINDOWS_PTHREAD_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef void *pthread_t;

typedef struct pthread_attr_t {
    int detached;
} pthread_attr_t;

#define PTHREAD_CREATE_JOINABLE 0
#define PTHREAD_CREATE_DETACHED 1

int pthread_create(pthread_t *thread, const pthread_attr_t *attr,
                   void *(*start_routine)(void *), void *arg);
int pthread_attr_init(pthread_attr_t *attr);
int pthread_attr_setdetachstate(pthread_attr_t *attr, int detachstate);
void pthread_exit(void *retval);

#ifdef __cplusplus
}
#endif

#endif /* PGAUDITLOGTOFILE_WINDOWS_PTHREAD_H */
