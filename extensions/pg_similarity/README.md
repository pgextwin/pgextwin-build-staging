# pg_similarity candidate (PG15-19 Windows x64)

Candidate only: not a formal pgextwin inclusion, not an official
upstream release, no upstream contact made from this candidate.

## Pinned upstream

- Repository: `eulerto/pg_similarity`
- Ref: `master` HEAD — **not** the `pg_similarity_1_0` tag
  (2018-03-27). Tag and master are not mixed. Master still ships
  control `default_version = '1.0'`, requires PostgreSQL 13+, and
  contains the qgram/GIN implementation plus the 2026-11-22
  "return 1 or 0 instead of NaN when a side has no tokens" change.
- Commit: `3a3ac5f5aaadce22d0dc303475f73ba90dfcd7a6`
- Tree: `2e25284cff67a53c7a5c3b475c715cc4f7353640`
- License: BSD-3-Clause (`licenses/COPYRIGHT`, byte-identical to the
  pinned upstream `COPYRIGHT`).

## qgram expectation difference: root cause and fix

Upstream master fails its own regression test5 (verified on
PostgreSQL 16.16, Linux): `qgram('', '')` returned `0.75` instead of
`1`, unnormalized `qgram('', 'euler')` returned `11` instead of `7`,
and `qgram('a', 'b')` returned `0.25` instead of `0`. The expected
output is right; the implementation is wrong:

- `tokenizeByGram()` assumed at least two characters. For `''` it
  read past the terminating NUL (undefined behaviour; the result
  varied between sessions, `1` in one and `0.75` in another) and
  invented four spurious tokens. For a one-character string it
  produced a spurious empty token shared by every one-character
  string.
- `patches/0001-qgram-empty-short-and-gin-index-consistency.patch`
  rebuilds the n-grams as windows of the blank-padded string, which
  is token-for-token identical for inputs of two or more bytes, gives
  a one-character string its three trigrams, and gives `''` no
  tokens (matching the other tokenizers and test5's stated rule:
  1.0 when neither side has tokens, 0.0 when only one has).
- The same patch fixes GIN: `gin_similarity_ops` indexed only alnum
  tokens while `qgram` (`~~~`) tokenizes by n-gram, so an index scan
  silently missed matches sharing no alnum token
  (`'abcdefghijk' ~~~ 'abcdefghij'`, qgram 0.8, was found by a
  sequential scan but not by an index scan). The patch indexes the
  union of alnum and n-gram tokens and falls back to
  `GIN_SEARCH_MODE_ALL` where a shared token is not necessary
  (threshold 0, euclidean at any threshold, word/camelcase
  tokenizers, query with no tokens). Existing
  `gin_similarity_ops` indexes from an unpatched build must be
  REINDEXed.
- It also replaces the locale-dependent `ctype.h` classes in
  `tokenizer.c` with ASCII-only ones. Passing negative `char` values
  for non-ASCII bytes is undefined behaviour, and in a Windows
  code-page locale some UTF-8 bytes are "alphanumeric" while in a
  UTF-8 locale none are, so Japanese text tokenized differently on
  Windows and Linux (caught by this candidate's first Windows run:
  `block('あいうえお', '!!')` differed). Non-ASCII bytes are now
  delimiters for the alnum/space/camelcase tokenizers everywhere;
  the n-gram tokenizer still sees the raw bytes.

Non-ASCII input is tokenized byte by byte: identical UTF-8 strings
score 1, and strings sharing a UTF-8 prefix share the n-grams
covering that prefix (e.g. `qgram('あ', 'い') = 0.4`). That is the
upstream design, unchanged by the patch; it is pinned down by the
new upstream regression test6 in the patch.

## Known limitations

- **Case-sensitive tokenization:** Although the upstream README states that tokens are lowercase, `PGS_IGNORE_CASE` never reaches `tokenizer.c` in the actual implementation. Uppercase and lowercase forms do not match each other (`block('EULER', 'euler') = 0`). This package ships with the current behaviour.
- **Byte-by-byte UTF-8 tokenization for non-ASCII input:** By upstream design, non-ASCII input is tokenized byte by byte in UTF-8. Identical strings score `1`, while `qgram` scores `0.4` for single differing Japanese characters.
- **`REINDEX` required for existing `gin_similarity_ops` indexes:** This build includes a pgextwin patch for empty/one-character `qgram` handling and GIN/sequential scan agreement. Existing `gin_similarity_ops` indexes built with an unpatched build must be `REINDEX`ed.
- **Unofficial build:** This is an unofficial Windows x64 build by pgextwin (not an official upstream release), built from pinned upstream `master` commit `3a3ac5f5aaadce22d0dc303475f73ba90dfcd7a6` (control version `1.0`, BSD-3-Clause).

## Verification

- Linux, PostgreSQL 16.16: upstream `make installcheck` fails test5
  before the patch and passes all 6 tests (test1–test5 plus the new
  test6: empty/one-character/non-ASCII qgram values and index vs
  sequential scan agreement) after it.
- Windows: `.github/workflows/pg-similarity-candidate.yml` builds
  the pinned upstream plus the patch with MSVC against PostgreSQL
  15, 16, 17, 18 and 19 (matrix, `fail-fast: false`), verifies all
  83 DLL exports, runs `tests/smoke.sql` (13 checks, including the
  case-sensitive tokenization limitation and GIN index scans) on a
  disposable cluster, and packages a candidate ZIP per major (DLL,
  control/SQL, `COPYRIGHT`, the patch, `NOTICE.md`).

## Files

- `extension.json` — candidate metadata and pins.
- `build-candidate.ps1` — pinned-identity check, patch application,
  MSVC build, smoke, packaging.
- `patches/0001-qgram-empty-short-and-gin-index-consistency.patch`
- `tests/smoke.sql`
- `licenses/COPYRIGHT`
