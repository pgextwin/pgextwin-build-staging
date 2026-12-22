/* Absolute-path Win32 diagnostic. Loads only the project-authored DLL supplied. */
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <wchar.h>
#include <stdio.h>
#include <stdlib.h>
typedef unsigned (__cdecl *marker_fn)(void);
int wmain(int argc, wchar_t *argv[])
{
    wchar_t canonical[4096], observed[4096];
    DWORD len, found;
    FILETIME creation, exited, kernel, user;
    ULARGE_INTEGER created;
    HMODULE mod;
    union { FARPROC raw; marker_fn typed; } marker;
    int input;
    if (argc != 2) return 2;
    if (wcslen(argv[1]) < 4 || argv[1][1] != L':' || argv[1][2] != L'\\') return 3;
    len = GetFullPathNameW(argv[1], (DWORD)_countof(canonical), canonical, NULL);
    if (len == 0 || (size_t)len >= _countof(canonical) || _wcsicmp(canonical, argv[1]) != 0)
        return 4;
    mod = LoadLibraryExW(canonical, NULL, LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR | LOAD_LIBRARY_SEARCH_SYSTEM32);
    if (mod == NULL) return 5;
    found = GetModuleFileNameW(mod, observed, (DWORD)_countof(observed));
    if (found == 0 || (size_t)found >= _countof(observed) || _wcsicmp(canonical, observed) != 0) {
        (void)FreeLibrary(mod); return 6;
    }
    marker.raw = GetProcAddress(mod, "pgw_fdw_provenance_marker");
    if (!marker.raw) { (void)FreeLibrary(mod); return 7; }
    if (marker.typed() != 0x19FD3u ||
        !GetProcessTimes(GetCurrentProcess(), &creation, &exited, &kernel, &user)) {
        (void)FreeLibrary(mod); return 8;
    }
    created.LowPart = creation.dwLowDateTime;
    created.HighPart = creation.dwHighDateTime;
    if (printf("READY|%lu|%llu|%04X\n", (unsigned long)GetCurrentProcessId(),
             (unsigned long long)created.QuadPart, 0x8664u) < 0 || fflush(stdout) != 0) {
        (void)FreeLibrary(mod); return 9;
    }
    input = fgetc(stdin); /* pipe from parent only; no sockets or named events */
    if (!FreeLibrary(mod)) return 10;
    if (input != 'Q') return 12;
    if (puts("OWNED_UNLOAD_OK") == EOF || fflush(stdout) != 0) return 11;
    return 0;
}
