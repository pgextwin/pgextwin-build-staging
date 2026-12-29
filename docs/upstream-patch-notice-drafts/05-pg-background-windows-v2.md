# Upstream Patch Notice Draft: pg_background (`windows-v2.patch`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `vibhorkum/pg_background` (GitHub Issues)
- **Upstream Search Check** (`windows OR msvc OR win32 OR pgextwin`):
  - `total_count: 13` (all closed; no open Windows/MSVC issues or PRs found at check time)
  - Notable historical closed items:
    - Issue `#2`: `Visual Studio 2015 patch and project files; works with EDB PostgreSQL 9.6, Windows 10, x64` (`https://github.com/vibhorkum/pg_background/issues/2`)
    - PR `#7`: `Adding build configuration for windows` (`https://github.com/vibhorkum/pg_background/pull/7`)
  - Upstream `HEAD` check: `src/pg_background.c` (`pgbg_sleep_with_backoff`) still calls `random()` unconditionally, while `pg_background_make_cookie` in the same file already uses `pg_strong_random()`.
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pg_background/patches/windows-v2.patch`
  - Blob SHA: `346a80656f8d4465f76cc76718aaf46fb8b1f32c` (`953` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pg_background/patches/windows-v2.patch`

---

## English Draft (GitHub Issue)

### Suggested Title

`[FYI] Windows/MSVC compatibility note: random() in pgbg_sleep_with_backoff()`

### Body

Hello `pg_background` maintainers,

I maintain `pgextwin`, an unofficial Windows x64 binary distribution project for PostgreSQL extensions. This is a brief informational note—not a request to add official Windows support or to merge a patch—sharing a small compatibility patch we carry downstream in `pgextwin/build`.

In `src/pg_background.c`, `pgbg_sleep_with_backoff()` currently calls POSIX `random()` to add polling jitter:

```c
if (*interval_us > 8)
    *interval_us += (long) (random() % (*interval_us / 8));
```

Because the POSIX `random()` entry point is absent from MSVC, compiling `pg_background` with MSVC fails at this call site. Since `pg_background_make_cookie()` in the same file already uses PostgreSQL's `pg_strong_random()`, our downstream patch guards the MSVC/Windows path with `#ifdef _WIN32` and uses `pg_strong_random()` there while keeping `random()` on non-Windows platforms:

```c
if (*interval_us > 8)
{
#ifdef _WIN32
    uint32 sample;

    /* The POSIX random() entry point is absent from MSVC. */
    if (pg_strong_random(&sample, sizeof(sample)))
        *interval_us += (long) (sample % (*interval_us / 8));
#else
    *interval_us += (long) (random() % (*interval_us / 8));
#endif
}
```

The full patch is available here for reference:
- https://github.com/pgextwin/build/blob/main/extensions/pg_background/patches/windows-v2.patch

Note on scope:
- This is strictly polling jitter rather than worker-identity generation, so skipping the jitter if `pg_strong_random()` were ever to return false is acceptable in our downstream build.
- Please feel free to disregard or close this issue if Windows/MSVC builds are outside the project's scope.

Thank you for maintaining `pg_background`.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

### タイトル案

`[FYI] Windows/MSVC 互換性メモ: pgbg_sleep_with_backoff() における random() の呼び出し`

### 本文

`pg_background` メンテナの皆様

PostgreSQL 拡張機能の非公式 Windows x64 バイナリ配布プロジェクト `pgextwin` を維持している大石です。本 Issue は公式 Windows サポートの追加やパッチの取り込みをお願いするものではなく、`pgextwin/build` 側で保持している小さな互換パッチの情報共有です。

現在 `src/pg_background.c` の `pgbg_sleep_with_backoff()` では、ポーリング時のジッタ付与に POSIX の `random()` が呼び出されています。

```c
if (*interval_us > 8)
    *interval_us += (long) (random() % (*interval_us / 8));
```

MSVC 環境には POSIX の `random()` エントリポイントが存在しないため、この呼び出し箇所でコンパイルが失敗します。同ファイル内の `pg_background_make_cookie()` では既に PostgreSQL の `pg_strong_random()` が使われているため、私共のダウンストリームパッチでは `#ifdef _WIN32` で分岐し、Windows では `pg_strong_random()` を使用し、非 Windows では既存の `random()` を維持しています。

```c
if (*interval_us > 8)
{
#ifdef _WIN32
    uint32 sample;

    /* The POSIX random() entry point is absent from MSVC. */
    if (pg_strong_random(&sample, sizeof(sample)))
        *interval_us += (long) (sample % (*interval_us / 8));
#else
    *interval_us += (long) (random() % (*interval_us / 8));
#endif
}
```

パッチ全文は以下から参照できます。
- https://github.com/pgextwin/build/blob/main/extensions/pg_background/patches/windows-v2.patch

補足:
- ここはワーカー識別子の生成ではなくポーリング用ジッタのため、万一 `pg_strong_random()` が `false` を返した場合にジッタをスキップする挙動としています。
- Windows/MSVC ビルドがプロジェクトの対象外であれば、そのまま無視・クローズしていただいて問題ありません。

`pg_background` のメンテナンスに感謝いたします。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/vibhorkum/pg_background/issues`（新規 FYI Issue）。
- **既存スレッド・PR との重複確認**: `windows OR msvc OR win32 OR pgextwin` 検索で 13 件ヒットしたがすべてクローズ済み（古い Issue `#2`、PR `#7` 等）。オープン中の競合・重複スレッドは確認されず。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pg_background/patches/windows-v2.patch`（blob `346a80656f8d4465f76cc76718aaf46fb8b1f32c`）の実体と完全に一致。
- **上流 `HEAD` 確認**: `src/pg_background.c` の `pgbg_sleep_with_backoff()` が引き続き `random()` を無条件呼び出ししていること、`pg_background_make_cookie()` が既に `pg_strong_random()` を使用していることを実体で確認済み。
- **未確認事項・断定回避**:
  - テスト済み PostgreSQL バージョン / MSVC バージョンの固定数値は未検証のため本文に含めていない。
  - パッチの `pg_strong_random()` が `false` を返した場合の挙動は、ダウンストリーム方針として記述し上流の設計要件とは断定していない。
  - 外部連絡先メールアドレスや未検証 URL は含めていない。
- **送信禁止確認**: 上流 `vibhorkum/pg_background` への送信は未実施。人間の確認・承認後にのみ送信すること。
