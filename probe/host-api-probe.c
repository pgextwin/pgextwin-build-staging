/*
 * Original, narrow Windows host-API functional observation.
 * No public-server or extension input; no network, no process enumeration,
 * no elevated collection, no host identifier or kernel instrumentation.
 */
#include <windows.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#if !defined(_M_X64)
#error AMD64 MSVC target required
#endif

enum { MAX_CACHE_BUFFER = 1024*1024, MAX_CACHE_RECORDS = 4096 };
typedef struct stats {
    DWORD count, min, max;
} stats;
typedef struct cache_result {
    stats data, instruction, unified, other;
    const char *status;
} cache_result;
static void add_stat(stats *s, DWORD size)
{
    if (s->count == 0 || size < s->min) s->min = size;
    if (s->count == 0 || size > s->max) s->max = size;
    ++s->count;
}
static int parse_caches(const unsigned char *p, size_t left, cache_result *out)
{
    static const size_t cache_base = offsetof(SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX, Cache);
    static const size_t size_need = offsetof(SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX, Size) + sizeof(DWORD);
    static const size_t csize = offsetof(CACHE_RELATIONSHIP, CacheSize);
    static const size_t clevel = offsetof(CACHE_RELATIONSHIP, Level);
    static const size_t ctype = offsetof(CACHE_RELATIONSHIP, Type);
    size_t seen = 0;
    while (left != 0) {
        DWORD size = 0, bytes = 0;
        LOGICAL_PROCESSOR_RELATIONSHIP rel;
        PROCESSOR_CACHE_TYPE t;
        BYTE level;
        if (++seen > MAX_CACHE_RECORDS || left < size_need) return 0;
        memcpy(&size, p + offsetof(SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX, Size), sizeof size);
        if ((size_t)size < cache_base + ctype + sizeof t || (size_t)size > left ||
            (size_t)size < cache_base + csize + sizeof bytes ||
            (size_t)size < cache_base + clevel + sizeof level) return 0;
        memcpy(&rel, p + offsetof(SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX, Relationship), sizeof rel);
        if (rel != RelationCache) return 0;
        memcpy(&level, p + cache_base + clevel, sizeof level);
        memcpy(&t, p + cache_base + ctype, sizeof t);
        memcpy(&bytes, p + cache_base + csize, sizeof bytes);
        if (level == 1) {
            if (bytes == 0 || bytes > 32*1024*1024) return 0;
            switch (t) {
            case CacheData: add_stat(&out->data, bytes); break;
            case CacheInstruction: add_stat(&out->instruction, bytes); break;
            case CacheUnified: add_stat(&out->unified, bytes); break;
            default: add_stat(&out->other, bytes); break;
            }
        }
        left -= size;
        p += size;
    }
    return 1;
}
static int observe_caches(cache_result *out)
{
    DWORD allocated = 0, actual = 0, e;
    unsigned char *body;
    ZeroMemory(out, sizeof *out);
    if (GetLogicalProcessorInformationEx(RelationCache, NULL, &allocated)) return 0;
    e = GetLastError();
    if (e == ERROR_NOT_SUPPORTED || e == ERROR_CALL_NOT_IMPLEMENTED) {
        out->status = "API_UNAVAILABLE";
        return 1;
    }
    if (e != ERROR_INSUFFICIENT_BUFFER || allocated == 0 || allocated > MAX_CACHE_BUFFER) return 0;
    body = malloc(allocated);
    if (body == NULL) return 0;
    actual = allocated;
    if (!GetLogicalProcessorInformationEx(RelationCache, (PSYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX)body, &actual)) {
        e = GetLastError();
        free(body);
        if (e == ERROR_INSUFFICIENT_BUFFER) {
            out->status = "TOPOLOGY_CHANGED";
            return 1;
        }
        return 0;
    }
    if (actual > allocated || actual == 0 || !parse_caches(body, actual, out)) {
        free(body);
        return 0;
    }
    free(body);
    out->status = out->data.count || out->instruction.count || out->unified.count || out->other.count ?
                  "OBSERVED_RECORDS" : "NO_L1_REPORTED";
    return 1;
}
static int limited_local_service(void)
{
    HANDLE h;
    DWORD out = 0;
    TOKEN_ELEVATION elevation;
    union { uint64_t align; BYTE bytes[1024]; } user_storage;
    union { uint64_t align; BYTE bytes[SECURITY_MAX_SID_SIZE]; } admins;
    BOOL member = TRUE;
    DWORD acap = (DWORD)sizeof admins.bytes;
    int ok;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &h)) return 0;
    ok = GetTokenInformation(h, TokenUser, user_storage.bytes, (DWORD)sizeof user_storage.bytes, &out) &&
         IsWellKnownSid(((TOKEN_USER *)(void *)user_storage.bytes)->User.Sid, WinLocalServiceSid) &&
         GetTokenInformation(h, TokenElevation, &elevation, (DWORD)sizeof elevation, &out) &&
         elevation.TokenIsElevated == 0;
    CloseHandle(h);
    return ok && CreateWellKnownSid(WinBuiltinAdministratorsSid, NULL, admins.bytes, &acap) &&
           CheckTokenMembership(NULL, admins.bytes, &member) && !member;
}
static int cache_json(char *buffer, size_t cap, stats s)
{
    return s.count ? snprintf(buffer, cap, "{\"records\":%lu,\"minBytes\":%lu,\"maxBytes\":%lu}",
        (unsigned long)s.count, (unsigned long)s.min, (unsigned long)s.max) : snprintf(buffer, cap, "null");
}
static int collect(wchar_t const *dest)
{
    SYSTEM_INFO si;
    MEMORYSTATUSEX memory;
    ULONGLONG t0, t1;
    DWORD total, nbytes = 0;
    const char *not_measured = "null";
    cache_result c;
    char records[4][100], b[2048];
    int n, ok;
    HANDLE h;
    if (!limited_local_service()) return 10;
    ZeroMemory(&si, sizeof si);
    GetNativeSystemInfo(&si);
    total = GetActiveProcessorCount(ALL_PROCESSOR_GROUPS);
    if (si.wProcessorArchitecture != PROCESSOR_ARCHITECTURE_AMD64 ||
        si.dwPageSize < 1024 || si.dwPageSize > 65536 || (si.dwPageSize & (si.dwPageSize-1)) != 0 ||
        si.dwNumberOfProcessors == 0 || total == 0 || si.dwNumberOfProcessors > total) return 11;
    ZeroMemory(&memory, sizeof memory);
    memory.dwLength = (DWORD)sizeof memory;
    if (!GlobalMemoryStatusEx(&memory) || memory.ullTotalPhys == 0 ||
        memory.ullAvailPhys > memory.ullTotalPhys) return 12;
    t0 = GetTickCount64();
    Sleep(120);
    t1 = GetTickCount64();
    if (t1 < t0 || t1-t0 < 70 || t1-t0 > 10000) return 13;
    if (!observe_caches(&c) || cache_json(records[0], sizeof records[0], c.data) <= 0 ||
        cache_json(records[1], sizeof records[1], c.instruction) <= 0 ||
        cache_json(records[2], sizeof records[2], c.unified) <= 0 ||
        cache_json(records[3], sizeof records[3], c.other) <= 0) return 14;
    n = snprintf(b, sizeof b, "{\"scope\":\"WINDOWS_OS_API_ONLY\",\"localService\":true,"
        "\"nonElevated\":true,\"administratorMember\":false,\"nativeArchitecture\":\"AMD64\","
        "\"nativePageSizeBytes\":%lu,\"getNativeSystemInfoProcessorCount\":%lu,\"allActiveLogicalProcessorCount\":%lu,"
        "\"bootElapsedMilliseconds\":%llu,\"elapsedDeltaMilliseconds\":%llu,"
        "\"physicalTotalBytes\":%llu,\"physicalAvailableBytes\":%llu,"
        "\"l1\":{\"status\":\"%s\",\"data\":%s,\"instruction\":%s,\"unified\":%s,\"other\":%s},"
        "\"linuxInodes\":%s,\"linuxSleepingProcessCount\":%s,\"linuxZombieProcessCount\":%s,"
        "\"linuxSwap\":%s,\"processIo\":%s,\"productAcceptance\":false}\n",
        (unsigned long)si.dwPageSize, (unsigned long)si.dwNumberOfProcessors, (unsigned long)total,
        (unsigned long long)t1, (unsigned long long)(t1-t0),
        (unsigned long long)memory.ullTotalPhys, (unsigned long long)memory.ullAvailPhys,
        c.status, records[0], records[1], records[2], records[3],
        not_measured, not_measured, not_measured, not_measured, not_measured);
    if (n < 1 || (size_t)n >= sizeof b) return 15;
    h = CreateFileW(dest, GENERIC_WRITE, 0, NULL, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, NULL);
    if (h == INVALID_HANDLE_VALUE) return 16;
    ok = WriteFile(h, b, (DWORD)n, &nbytes, NULL) && nbytes == (DWORD)n && FlushFileBuffers(h);
    if (!CloseHandle(h)) ok = 0;
    return ok ? 0 : 17;
}
int wmain(int argc, wchar_t **argv)
{
    if (argc != 2 || argv[1][0] == L'\0') return 2;
    return collect(argv[1]);
}
