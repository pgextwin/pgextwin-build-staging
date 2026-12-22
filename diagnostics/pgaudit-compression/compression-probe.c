/* Keep the functional assertions live in a Release build. */
#ifdef NDEBUG
#undef NDEBUG
#endif
/* Functional-only ABI and ordinary round-trip probe, not a PostgreSQL test. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "zlib.h"
#include "lz4.h"
#include "lz4frame.h"
#define ZSTD_STATIC_LINKING_ONLY
#include "zstd.h"

static const unsigned char original[] =
    "audit-file abi smoke: normal local synthetic data\n";
static void *allocate_with_counter(void *opaque, size_t sz) {
    size_t *calls = opaque; ++*calls; return malloc(sz);
}
static void free_with_counter(void *ignored, void *p) {
    (void)ignored; free(p);
}
static void test_zlib(void) {
    unsigned char encoded[256], decoded[sizeof(original)];
    z_stream s = {0}, out = {0};
    size_t payload_n = sizeof(original);
    assert(compressBound((uLong)payload_n) < sizeof(encoded));
    assert(deflateInit2(&s, Z_BEST_SPEED, Z_DEFLATED, 15 + 16, 8, Z_DEFAULT_STRATEGY) == Z_OK);
    for (int i = 0; i < 2; ++i) {
        if (i) assert(deflateReset(&s) == Z_OK);
        s.next_in = (Bytef *)original;
        s.avail_in = (uInt)payload_n;
        s.next_out = encoded;
        s.avail_out = sizeof(encoded);
        assert(deflate(&s, Z_FINISH) == Z_STREAM_END);
        size_t encoded_n = s.total_out;
        assert(encoded_n > 2 && encoded[0] == 0x1f && encoded[1] == 0x8b);
        memset(&out, 0, sizeof(out));
        assert(inflateInit2(&out, 15 + 16) == Z_OK);
        out.next_in = encoded;
        out.avail_in = (uInt)encoded_n;
        out.next_out = decoded;
        out.avail_out = sizeof(decoded);
        assert(inflate(&out, Z_FINISH) == Z_STREAM_END);
        assert(out.total_out == payload_n && memcmp(original, decoded, payload_n) == 0);
        assert(inflateEnd(&out) == Z_OK);
    }
    assert(deflateEnd(&s) == Z_OK);
    printf("zlib %s gzip static ABI and round-trip PASS\n", zlibVersion());
}
static void test_lz4(void) {
    unsigned char encoded[256], decoded[sizeof(original)];
    LZ4F_preferences_t prefs = {0};
    LZ4F_dctx *d = NULL;
    const size_t size_bound = LZ4F_compressFrameBound(sizeof original, &prefs);
    assert(!LZ4F_isError(size_bound) && size_bound <= sizeof(encoded));
    size_t input_n = LZ4F_compressFrame(encoded, sizeof(encoded), original, sizeof(original), &prefs);
    size_t decoded_n = sizeof(decoded);
    assert(!LZ4F_isError(input_n));
    assert(!LZ4F_isError(LZ4F_createDecompressionContext(&d, LZ4F_VERSION)));
    size_t ret = LZ4F_decompress(d, decoded, &decoded_n, encoded, &input_n, NULL);
    if (LZ4F_isError(ret)) fputs(LZ4F_getErrorName(ret), stderr);
    assert(ret == 0);
    assert(decoded_n == sizeof(original) && memcmp(original, decoded, decoded_n) == 0);
    assert(!LZ4F_isError(LZ4F_freeDecompressionContext(d)));
    printf("LZ4 %s frame API %u static ABI and round-trip PASS\n", LZ4_versionString(), (unsigned)LZ4F_getVersion());
}
static void test_zstd(void) {
    unsigned char encoded[256], decoded[sizeof(original)];
    size_t calls = 0;
    ZSTD_customMem mem = {allocate_with_counter, free_with_counter, &calls};
    ZSTD_CCtx *ctx = ZSTD_createCCtx_advanced(mem);
    assert(ctx && calls > 0 && ZSTD_compressBound(sizeof(original)) <= sizeof(encoded));
    size_t n = ZSTD_compressCCtx(ctx, encoded, sizeof(encoded), original, sizeof(original), 1);
    if (ZSTD_isError(n)) fputs(ZSTD_getErrorName(n), stderr);
    assert(!ZSTD_isError(n));
    size_t out = ZSTD_decompress(decoded, sizeof(decoded), encoded, n);
    if (ZSTD_isError(out)) fputs(ZSTD_getErrorName(out), stderr);
    assert(out == sizeof(original) && memcmp(original, decoded, out) == 0);
    assert(!ZSTD_isError(ZSTD_freeCCtx(ctx)));
    printf("Zstandard %s custom-allocation static ABI and round-trip PASS\n", ZSTD_versionString());
}
int main(void) {
    test_zlib(); test_lz4(); test_zstd();
    return 0;
}
