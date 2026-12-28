/*
 * windows-pthread.c - minimal Win32 pthread shim implementation for
 * the pgauditlogtofile candidate (see pthread.h in this directory).
 * pgextwin addition; no upstream source file is modified.
 *
 * The only upstream thread is the experimental auto-close thread,
 * created detached, which sleeps in one-minute steps and closes the
 * audit file descriptor after inactivity. CreateThread plus
 * CloseHandle (detached semantics) covers that use.
 */
#include "pthread.h"

#include <windows.h>
#include <process.h>

typedef struct {
    void *(*start_routine)(void *);
    void *arg;
} pthread_shim_start;

static unsigned __stdcall pthread_shim_thread_main(void *opaque)
{
    pthread_shim_start *start = (pthread_shim_start *)opaque;
    void *(*routine)(void *) = start->start_routine;
    void *arg = start->arg;

    HeapFree(GetProcessHeap(), 0, start);
    (void)routine(arg);
    return 0;
}

int
pthread_create(pthread_t *thread, const pthread_attr_t *attr,
               void *(*start_routine)(void *), void *arg)
{
    pthread_shim_start *start;
    HANDLE handle;

    start = (pthread_shim_start *)HeapAlloc(GetProcessHeap(), 0,
                                            sizeof(pthread_shim_start));
    if (start == NULL)
        return 12; /* ENOMEM */

    start->start_routine = start_routine;
    start->arg = arg;

    handle = (HANDLE)_beginthreadex(NULL, 0, pthread_shim_thread_main,
                                     start, 0, NULL);
    if (handle == NULL) {
        HeapFree(GetProcessHeap(), 0, start);
        return 11; /* EAGAIN */
    }

    if (thread != NULL)
        *thread = (pthread_t)handle;

    if (attr != NULL && attr->detached) {
        /* Detached: nobody will join, release the handle now. The
         * thread itself keeps running. */
        CloseHandle(handle);
        if (thread != NULL)
            *thread = NULL;
    }

    return 0;
}

int
pthread_attr_init(pthread_attr_t *attr)
{
    if (attr == NULL)
        return 22; /* EINVAL */
    attr->detached = 0;
    return 0;
}

int
pthread_attr_setdetachstate(pthread_attr_t *attr, int detachstate)
{
    if (attr == NULL)
        return 22; /* EINVAL */
    if (detachstate != PTHREAD_CREATE_JOINABLE &&
        detachstate != PTHREAD_CREATE_DETACHED)
        return 22; /* EINVAL */
    attr->detached = (detachstate == PTHREAD_CREATE_DETACHED);
    return 0;
}

void
pthread_exit(void *retval)
{
    (void)retval;
    _endthreadex(0);
}
