/* Self-contained pgextwin diagnostic. No PostgreSQL, ETW session, ACL or registry change. */
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0602
#include <winsock2.h>
#include <windows.h>
#include <realtimeapiset.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <wchar.h>
#include <errno.h>
#include <string.h>


enum { UNIT = 65536, ROUNDS = 32, TCPUNIT = 4096 };
typedef struct {
    unsigned long win_error, cycle_error;
    uint64_t created, qpc1, qpc2, cycles;
    IO_COUNTERS io;
} sample;

static int local_service;
static unsigned long integrity_rid;
static uint64_t qpc_frequency;
static unsigned char *buffer;
static FILE *observations;
static FILE *phase;
static const char *token_stage = "TOKEN_OPEN";
static volatile uint64_t spin_sink = 1;

static void record_phase(const char *marker)
{
    if (phase) {
        fputs(marker, phase);
        fputc('\n', phase);
        fflush(phase);
    }
}

static int standard_token(void)
{
    union { TOKEN_USER user; TOKEN_MANDATORY_LABEL label; unsigned char mem[1024]; } data;
    DWORD n = 0;
    const DWORD group_header_size = (DWORD) FIELD_OFFSET(TOKEN_GROUPS, Groups);
    TOKEN_ELEVATION elevation = {0};
    TOKEN_TYPE typ = TokenImpersonation;
    TOKEN_GROUPS *groups = NULL;
    HANDLE token = NULL;
    int ok = 0;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &token))
        return 0;
    token_stage = "TOKEN_TYPE_ELEVATION_USER";
    if (GetTokenInformation(token, TokenType, &typ, (DWORD) sizeof typ, &n) && typ == TokenPrimary &&
        GetTokenInformation(token, TokenElevation, &elevation, (DWORD) sizeof elevation, &n) &&
        elevation.TokenIsElevated == 0 &&
        GetTokenInformation(token, TokenUser, &data, (DWORD) sizeof data, &n)) {
        local_service = IsWellKnownSid(data.user.User.Sid, WinLocalServiceSid) != 0;
        token_stage = local_service ? "TOKEN_INTEGRITY" : "TOKEN_SID";
        if (GetTokenInformation(token, TokenIntegrityLevel, &data, (DWORD) sizeof data, &n) &&
            IsValidSid(data.label.Label.Sid)) {
            UCHAR cnt = *GetSidSubAuthorityCount(data.label.Label.Sid);
            if (cnt) {
                integrity_rid = *GetSidSubAuthority(data.label.Label.Sid, (DWORD) (cnt - 1));
                ok = integrity_rid < SECURITY_MANDATORY_HIGH_RID &&
                     integrity_rid >= SECURITY_MANDATORY_MEDIUM_RID;
            }
        }
    }
    if (ok && local_service) {
        token_stage = "TOKEN_GROUPS";
        DWORD need = 0;
        ok = 0;
        if (!GetTokenInformation(token, TokenGroups, NULL, 0, &need) &&
            GetLastError() == ERROR_INSUFFICIENT_BUFFER && need >= sizeof(TOKEN_GROUPS) &&
            need <= 65536) {
            groups = HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, need);
            if (groups && GetTokenInformation(token, TokenGroups, groups, need, &n) &&
                n <= need && n >= group_header_size &&
                groups->GroupCount <= (n - group_header_size) / sizeof(SID_AND_ATTRIBUTES)) {
                DWORD i;
                ok = 1;
                for (i = 0; i < groups->GroupCount; ++i)
                    if (IsWellKnownSid(groups->Groups[i].Sid, WinBuiltinAdministratorsSid)) ok = 0;
            }
            if (groups) HeapFree(GetProcessHeap(), 0, groups);
        }
    } else {
        ok = 0;
    }
    CloseHandle(token);
    return ok;
}

static sample take(HANDLE process)
{
    sample s = {0};
    FILETIME creation, exited, kernel, user;
    LARGE_INTEGER a, b;
    DWORD alive = 0;
    ULONG64 cycles = 0;
    if (!QueryPerformanceCounter(&a) || !GetExitCodeProcess(process, &alive) ||
        alive != STILL_ACTIVE || !GetProcessTimes(process, &creation, &exited, &kernel, &user)) {
        s.win_error = ERROR_INVALID_DATA;
        return s;
    }
    s.qpc1 = (uint64_t) a.QuadPart;
    s.created = ((uint64_t) creation.dwHighDateTime << 32) | creation.dwLowDateTime;
    if (!GetProcessIoCounters(process, &s.io))
        s.win_error = GetLastError();
    if (!QueryProcessCycleTime(process, &cycles))
        s.cycle_error = GetLastError();
    else
        s.cycles = cycles;
    if (!QueryPerformanceCounter(&b))
        s.win_error = ERROR_INVALID_DATA;
    else
        s.qpc2 = (uint64_t) b.QuadPart;
    return s;
}

static void emit_sample(const sample *s)
{
    fprintf(observations, "{\"ioWinError\":%lu,\"cycleWinError\":%lu,\"created100ns\":%" PRIu64
           ",\"qpcBegin\":%" PRIu64 ",\"qpcEnd\":%" PRIu64 ",\"cycles\":%" PRIu64
           ",\"io\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 "]}",
           s->win_error, s->cycle_error, s->created, s->qpc1, s->qpc2, s->cycles,
           (uint64_t) s->io.ReadOperationCount, (uint64_t) s->io.WriteOperationCount,
           (uint64_t) s->io.OtherOperationCount, (uint64_t) s->io.ReadTransferCount,
           (uint64_t) s->io.WriteTransferCount, (uint64_t) s->io.OtherTransferCount);
}

static void emit(const char *name, DWORD pid, const char *domain, DWORD fixture_error,
                 DWORD moved, const sample *before, const sample *after)
{
    fprintf(observations, "{\"case\":\"%s\",\"pid\":%lu,\"observerPid\":%lu,\"localService\":%s,"
           "\"integrityRid\":%lu,\"notElevated\":true,\"primaryToken\":true,\"administratorsGroupAbsent\":true,\"qpcFrequency\":%" PRIu64
           ",\"fixtureErrorDomain\":\"%s\",\"fixtureError\":%lu,\"fixtureBytes\":%lu,\"before\":",
           name, pid, GetCurrentProcessId(), local_service ? "true" : "false", integrity_rid,
           qpc_frequency, domain, fixture_error, moved);
    emit_sample(before);
    fputs(",\"after\":", observations);
    emit_sample(after);
    fputs("}\n", observations);
    fflush(observations);
}

static DWORD file_loop(HANDLE h, int write, DWORD *moved)
{
    LARGE_INTEGER zero;
    DWORD i, n;
    zero.QuadPart = 0;
    if (!SetFilePointerEx(h, zero, NULL, FILE_BEGIN))
        return GetLastError();
    *moved = 0;
    for (i = 0; i < (DWORD) ROUNDS; i++) {
        BOOL ok = write ? WriteFile(h, buffer, UNIT, &n, NULL) : ReadFile(h, buffer, UNIT, &n, NULL);
        if (!ok)
            return GetLastError();
        if (n != UNIT)
            return ERROR_HANDLE_EOF;
        *moved += n;
        if (!write) {
            DWORD j;
            for (j = 0; j < n; ++j)
                if (buffer[j] != 0x4b)
                    return ERROR_INVALID_DATA;
        }
    }
    return 0;
}

static void file_case(HANDLE h, const char *name, int write, DWORD open_error)
{
    HANDLE self = GetCurrentProcess();
    DWORD moved = 0, error = open_error;
    sample b = take(self), a;
    if (!error)
        error = file_loop(h, write, &moved);
    a = take(self);
    emit(name, GetCurrentProcessId(), "Win32", error, moved, &b, &a);
}

/* IPv4 loopback only, ephemeral, both ends in this disposable process. */
static void tcp_case(void)
{
    struct sockaddr_in dst = {0}, src = {0}, peer = {0};
    int n = (int) sizeof dst, srcn = (int) sizeof src, peern = (int) sizeof peer;
    WSADATA wsa;
    SOCKET ls = INVALID_SOCKET, cs = INVALID_SOCKET, ss = INVALID_SOCKET;
    const DWORD timeout = 1500;
    unsigned char rb[TCPUNIT], tx[TCPUNIT];
    DWORD moved = 0, error = 0, i;
    HANDLE self = GetCurrentProcess();
    sample b = {0}, a = {0};
    int ready = 0, code = WSAStartup(MAKEWORD(2, 2), &wsa);
    if (code) { error = (DWORD) code; goto done; }
    ready = 1;
    ls = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    cs = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (ls == INVALID_SOCKET || cs == INVALID_SOCKET) goto wsa_error;
    dst.sin_family = AF_INET;
    dst.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(ls, (const struct sockaddr *) &dst, (int) sizeof dst) || listen(ls, 1) ||
        getsockname(ls, (struct sockaddr *) &dst, &n) ||
        connect(cs, (const struct sockaddr *) &dst, n) ||
        getsockname(cs, (struct sockaddr *) &src, &srcn))
        goto wsa_error;
    ss = accept(ls, (struct sockaddr *) &peer, &peern);
    if (ss == INVALID_SOCKET) goto wsa_error;
    if (peer.sin_family != AF_INET || peer.sin_addr.s_addr != htonl(INADDR_LOOPBACK) ||
        peer.sin_port != src.sin_port) { error = WSAECONNABORTED; goto done; }
    if (setsockopt(ss, SOL_SOCKET, SO_RCVTIMEO, (const char *) &timeout, (int) sizeof timeout) ||
        setsockopt(cs, SOL_SOCKET, SO_SNDTIMEO, (const char *) &timeout, (int) sizeof timeout))
        goto wsa_error;
    memset(tx, 0x6b, sizeof tx);
    b = take(self);
    for (i = 0; i < (DWORD) ROUNDS; i++) {
        int total = 0;
        while (total < TCPUNIT) {
            int got = send(cs, (const char *) tx + total, TCPUNIT - total, 0);
            if (got == SOCKET_ERROR) goto wsa_error;
            if (got == 0) { error = WSAECONNABORTED; goto done; }
            total += got;
        }
        total = 0;
        while (total < TCPUNIT) {
            int got = recv(ss, (char *) rb + total, TCPUNIT - total, 0);
            if (got == SOCKET_ERROR) goto wsa_error;
            if (got == 0) { error = WSAECONNABORTED; goto done; }
            total += got;
        }
        if (memcmp(tx, rb, sizeof tx)) { error = WSAECONNABORTED; goto done; }
        moved += TCPUNIT;
    }
    goto done;
wsa_error:
    error = (DWORD) WSAGetLastError();
    if (!error) error = WSAEFAULT;
done:
    a = take(self);
    if (!b.created) b = a;
    emit("tcp-loopback", GetCurrentProcessId(), "WSA", error, moved, &b, &a);
    if (ss != INVALID_SOCKET) closesocket(ss);
    if (cs != INVALID_SOCKET) closesocket(cs);
    if (ls != INVALID_SOCKET) closesocket(ls);
    if (ready) WSACleanup();
}



int wmain(int argc, wchar_t **argv)
{
    const wchar_t name[] = L"kcache-io-disposable-fixture.bin";
    const DWORD share = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE;
    HANDLE fixture, direct, self = GetCurrentProcess();
    DWORD moved = 0, err, derror;
    LARGE_INTEGER freq;
    size_t i;
    sample a, b;
    /* Never overwrite files in the checked, disposable task working directory. */
    if (argc != 2 || wcscmp(argv[1], L"--self-fixtures") != 0) return 2;
    if (_wfopen_s(&phase, L"probe-stage.txt", L"wx") != 0 || !phase) return 2;
    record_phase("ENTER");
    if (!standard_token()) {
        record_phase(token_stage);
        if (integrity_rid) {
            fprintf(phase, "INTEGRITY_%lu\n", integrity_rid);
        }
        fclose(phase);
        return 3;
    }
    record_phase("TOKEN_OK");
    if (!QueryPerformanceFrequency(&freq) || freq.QuadPart <= 0) {
        record_phase("QPC_DENIED"); fclose(phase); return 4;
    }
    qpc_frequency = (uint64_t) freq.QuadPart;
    if (_wfopen_s(&observations, L"fixtures.jsonl", L"wx") != 0 || !observations) {
        record_phase("OUTPUT_OPEN_DENIED"); fclose(phase); return 5;
    }
    record_phase("OUTPUT_OPEN");
    buffer = VirtualAlloc(NULL, UNIT, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!buffer) { record_phase("VIRTUAL_ALLOC_DENIED"); fclose(observations); fclose(phase); return 6; }
    memset(buffer, 0x4b, UNIT);
    fixture = CreateFileW(name, GENERIC_READ | GENERIC_WRITE, share, NULL, CREATE_NEW,
                         FILE_FLAG_DELETE_ON_CLOSE | FILE_FLAG_OPEN_REPARSE_POINT, NULL);
    if (fixture == INVALID_HANDLE_VALUE) {
        record_phase("FIXTURE_CREATE_DENIED");
        VirtualFree(buffer, 0, MEM_RELEASE);
        fclose(observations); fclose(phase); return 7;
    }
    err = file_loop(fixture, 1, &moved);
    if (!err && !FlushFileBuffers(fixture)) err = GetLastError();
    if (!err) err = file_loop(fixture, 0, &moved); /* Prime the cache before the measured window. */
    if (err) {
        record_phase("FIXTURE_SEED_DENIED");
        CloseHandle(fixture);
        VirtualFree(buffer, 0, MEM_RELEASE);
        fclose(observations); fclose(phase); return 8;
    }
    record_phase("FIXTURE_SEED_OK");
    b = take(self);
    a = take(self);
    emit("idle", GetCurrentProcessId(), "Win32", 0, 0, &b, &a);
    b = take(self);
    for (i = 0; i < (size_t) 10000000; i++) spin_sink = spin_sink * UINT64_C(6364136223846793005) + 1;
    a = take(self);
    emit("cpu-only", GetCurrentProcessId(), "Win32", 0, 0, &b, &a);
    file_case(fixture, "warm-file-read", 0, 0);
    file_case(fixture, "buffered-file-write", 1, 0);
    /* Flush is intentionally separate: background/cache-manager I/O may not belong to this window. */
    b = take(self);
    err = FlushFileBuffers(fixture) ? 0 : GetLastError();
    a = take(self);
    emit("flush", GetCurrentProcessId(), "Win32", err, 0, &b, &a);
    direct = CreateFileW(name, GENERIC_READ | GENERIC_WRITE, share, NULL, OPEN_EXISTING,
                        FILE_FLAG_NO_BUFFERING | FILE_FLAG_WRITE_THROUGH | FILE_FLAG_OPEN_REPARSE_POINT, NULL);
    derror = direct == INVALID_HANDLE_VALUE ? GetLastError() : 0;
    file_case(direct, "unbuffered-file-read", 0, derror);
    file_case(direct, "unbuffered-file-write", 1, derror);
    if (direct != INVALID_HANDLE_VALUE) CloseHandle(direct);
    tcp_case();

    CloseHandle(fixture);
    VirtualFree(buffer, 0, MEM_RELEASE);
    if (ferror(observations)) {
        record_phase("OUTPUT_WRITE_FAILED"); fclose(observations); fclose(phase); return 9;
    }
    if (fclose(observations) != 0) {
        record_phase("OUTPUT_CLOSE_FAILED"); fclose(phase); return 9;
    }
    record_phase("FIXTURES_DONE"); fclose(phase);
    return 0;
}
