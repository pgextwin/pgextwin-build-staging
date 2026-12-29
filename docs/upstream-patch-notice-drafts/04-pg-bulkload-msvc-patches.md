# Upstream Patch Notice Draft: pg_bulkload (7 MSVC patches)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `ossc-db/pg_bulkload` (GitHub Issues)
- **Related Upstream Items Checked**:
  - Open PR `#151`: `Remove about Windows environment description.` (`KenichiroTanaka`) — `https://github.com/ossc-db/pg_bulkload/pull/151`
  - Open PR `#183`: `Fix MULTI_PROCESS parallel mode (QueueRead peer disconnect, lock groups)` (`vlad-lesin`) — `https://github.com/ossc-db/pg_bulkload/pull/183`
  - Open Issue `#135`: `Cannot Make` (`d4munche3z`) — `https://github.com/ossc-db/pg_bulkload/issues/135`
  - Closed Issues checked: `#157`, `#50`, `#15` (`Building on Windows (x64)`)
- **Evidence Patches in `pgextwin/build`** (`extensions/pg_bulkload/patches/`):
  1. `msvc-call-conditional-directives.patch` — blob `5a021cd9d9bf6f7d1683517bbfd58527816f7c24` (`12,353` bytes, `507` lines; accompanied by `msvc-call-conditional-directives.json`) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-call-conditional-directives.patch`
  2. `msvc-format-attributes.patch` — blob `67f1e88d866c6a5f536b767bd94ca5b834708a38` (`1,178` bytes, `40` lines) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-format-attributes.patch`
  3. `msvc-iovec-owner.patch` — blob `f0c345079af6ffaafc05726f10e632295c0bb3f9` (`340` bytes, `18` lines) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-iovec-owner.patch`
  4. `msvc-macro-arguments.patch` — blob `f4134fd2d2d1d470d19248b35bb1019b2e46b6ab` (`5,794` bytes, `172` lines; accompanied by `msvc-macro-arguments.json`) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-macro-arguments.patch`
  5. `msvc-native-ipc.patch` — blob `4e48ade386219c19b6f539c75b8548eafd5da0b5` (`2,006` bytes, `69` lines) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-native-ipc.patch`
  6. `msvc-wait-results.patch` — blob `6196c57c166ac3503f8393b7ee38de84935f7f8d` (`2,657` bytes, `118` lines) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-wait-results.patch`
  7. `msvc-winsock-errno.patch` — blob `418d32453138f1fc798a2eeca10fcaf97f4c1dac` (`229` bytes, `11` lines) — `https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-winsock-errno.patch`

---

## English Draft (GitHub Issue)

### Suggested Title

`[FYI] Downstream MSVC/Windows compatibility patches from pgextwin (7 patches)`

### Body

Hello `pg_bulkload` maintainers,

I maintain `pgextwin`, an unofficial Windows x64 binary distribution project for PostgreSQL extensions. I noticed there is an open PR (#151) regarding Windows environment documentation, so I want to be clear up front: this issue is purely informational. I am not asking the project to restore official Windows support or to merge these patches.

To help anyone who may look into Windows/MSVC builds in the future (or in case any of the generic fixes are useful on their own), I wanted to share the 7 small MSVC/Windows compatibility patches we currently carry downstream in `pgextwin/build`:

1. **`msvc-call-conditional-directives.patch`**
   - Moves `#if PG_VERSION_NUM ...` preprocessor directives out of function signatures and call arguments (for example, `GetSegmentPath` and `ClearLoadedPage` in `bin/recovery.c`, as well as files under `lib/`) so MSVC's preprocessor can parse them.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-call-conditional-directives.patch

2. **`msvc-macro-arguments.patch`**
   - Moves `#if PG_VERSION_NUM ...` directives out of macro argument lists such as `ereport(...)` (e.g., `lib/parser_csv.c`, `lib/reader.c`, `lib/pg_btree.c`, `lib/source.c`, and writer files) for MSVC preprocessor compatibility.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-macro-arguments.patch

3. **`msvc-format-attributes.patch`**
   - Guards `__attribute__((format(...)))` behind `#if defined(__GNUC__)` and falls back to PostgreSQL's `pg_attribute_printf(...)` in `include/logger.h` and `bin/pgut/pgut.h`.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-format-attributes.patch

4. **`msvc-iovec-owner.patch`**
   - In `lib/pgut/pgut-ipc.h`, includes `"port/pg_iovec.h"` on `WIN32` for `PG_VERSION_NUM >= 140000` instead of redefining `struct iovec`.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-iovec-owner.patch

5. **`msvc-native-ipc.patch`**
   - In `lib/pgut/pgut-ipc.c`, guards `<sys/ipc.h>` and `<sys/shm.h>` with `#ifndef WIN32`, resets `SetLastError(ERROR_SUCCESS)` before `CreateFileMappingA`, closes the handle before retrying on `ERROR_ALREADY_EXISTS`, and closes the handle before `elog(ERROR, ...)` when `MapViewOfFile` fails.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-native-ipc.patch

6. **`msvc-wait-results.patch`**
   - In `lib/pgut/pgut-pthread.c` (and `bin/pg_bulkload_win32.c`), handles `WaitForSingleObject` return codes explicitly (`WAIT_OBJECT_0`, `WAIT_TIMEOUT`, `WAIT_FAILED`) via a helper instead of relying on stale `LastError` values.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-wait-results.patch

7. **`msvc-winsock-errno.patch`**
   - In `bin/pg_bulkload_win32.c`, maps `WSAENOTSOCK` to `ENOTSOCK` instead of `EBADFD`.
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-winsock-errno.patch

Two notes on scope before you spend any time on this:
- We have not yet verified whether all 7 patches apply cleanly to the very latest upstream `HEAD` or checked for potential overlap with open PR #183 (parallel mode changes).
- No specific action is requested; please feel free to close this issue or use any piece of it however you see fit.

Thank you for maintaining `pg_bulkload`.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

### タイトル案

`[FYI] pgextwin で保持している MSVC/Windows 互換パッチの共有（7件）`

### 本文

`pg_bulkload` メンテナの皆様

PostgreSQL 拡張機能の非公式 Windows x64 バイナリ配布プロジェクト `pgextwin` を維持している大石です。Windows 環境の記述に関するオープン中の PR（#151）があることは把握しておりますので、最初に明確にしておきますが、本 Issue はあくまで情報共有のみを目的としたものです。公式の Windows サポート復活や、これらパッチの取り込みをお願いするものではありません。

将来 Windows/MSVC ビルドを確認される方がいる場合や、汎用的な修正部分が何らかの参考になる場合に備え、現在 `pgextwin/build` 側で保持している MSVC/Windows 互換パッチ 7 件を共有いたします。

1. **`msvc-call-conditional-directives.patch`**
   - `#if PG_VERSION_NUM ...` のプリプロセッサディレクティブを関数シグネチャや呼び出し引数の外へ移動し（例：`bin/recovery.c` の `GetSegmentPath` や `ClearLoadedPage`、`lib/` 配下の各ファイル）、MSVC のプリプロセッサで解釈できるようにする修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-call-conditional-directives.patch

2. **`msvc-macro-arguments.patch`**
   - `ereport(...)` などのマクロ引数リスト内にある `#if PG_VERSION_NUM ...` ディレクティブを外側へ移動し（例：`lib/parser_csv.c`、`lib/reader.c`、`lib/pg_btree.c`、`lib/source.c`、および各 writer ファイル）、MSVC プリプロセッサとの互換性を確保する修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-macro-arguments.patch

3. **`msvc-format-attributes.patch`**
   - `include/logger.h` と `bin/pgut/pgut.h` において、`__attribute__((format(...)))` を `#if defined(__GNUC__)` で囲み、それ以外では PostgreSQL の `pg_attribute_printf(...)` を使用する修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-format-attributes.patch

4. **`msvc-iovec-owner.patch`**
   - `lib/pgut/pgut-ipc.h` において、`WIN32` かつ `PG_VERSION_NUM >= 140000` の場合に `struct iovec` を再定義せず `"port/pg_iovec.h"` をインクルードする修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-iovec-owner.patch

5. **`msvc-native-ipc.patch`**
   - `lib/pgut/pgut-ipc.c` において、`<sys/ipc.h>` と `<sys/shm.h>` を `#ifndef WIN32` で囲み、`CreateFileMappingA` 前に `SetLastError(ERROR_SUCCESS)` を呼び出し、`ERROR_ALREADY_EXISTS` 時はリトライ前にハンドルを閉じ、`MapViewOfFile` 失敗時は `elog(ERROR, ...)` 前にハンドルを閉じる修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-native-ipc.patch

6. **`msvc-wait-results.patch`**
   - `lib/pgut/pgut-pthread.c`（および `bin/pg_bulkload_win32.c`）において、古い `LastError` の値に依存せず、ヘルパー経由で `WaitForSingleObject` の戻り値（`WAIT_OBJECT_0`、`WAIT_TIMEOUT`、`WAIT_FAILED`）を明示的に処理する修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-wait-results.patch

7. **`msvc-winsock-errno.patch`**
   - `bin/pg_bulkload_win32.c` において、`WSAENOTSOCK` を `EBADFD` ではなく `ENOTSOCK` へ対応付ける修正です。
   - https://github.com/pgextwin/build/blob/main/extensions/pg_bulkload/patches/msvc-winsock-errno.patch

なお、範囲について 2 点補足いたします。
- 上記 7 パッチが上流の最新 `HEAD` にそのまま適用できるか、またオープン中の PR #183（並列モード変更）と重複・競合しないかは未確認です。
- 具体的な対応をお願いするものではありませんので、そのままクローズしていただいても、必要な箇所だけ参考にしていただいても構いません。

`pg_bulkload` のメンテナンスに感謝いたします。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/ossc-db/pg_bulkload/issues`（新規 Issue として起票。PR `#151` へのコメントではなく独立した FYI Issue が適切か、送信前に最終判断）。
- **既存スレッド・PR との整合**:
  - オープン PR `#151`（`Remove about Windows environment description.`）の存在を踏まえ、「Windows サポート復活・取り込み要求ではない」旨を冒頭と末尾で明記済み。
  - オープン PR `#183`（`Fix MULTI_PROCESS parallel mode (QueueRead peer disconnect, lock groups)`）との競合・重複有無は未確認であることを明記済み。
  - オープン Issue `#135`（`Cannot Make`）は Linux/一般的なビルド問題か未確認のため本文では無理に結びつけていない。
- **根拠パッチの網羅性**: `pgextwin/build` `extensions/pg_bulkload/patches/` の `msvc-*.patch` 全 7 件（URL・blob SHA・サイズ・主要変更ファイル）を記載済み。付随する `.json` ファイル 2 件（`msvc-call-conditional-directives.json`, `msvc-macro-arguments.json`）は本文からリンクしていないため、必要に応じて追記可能。
- **未確認事項・断定回避**:
  - テスト済み PostgreSQL バージョン / MSVC バージョンの固定数値は未検証のため本文に含めていない。
  - 上流最新 `HEAD` への適用可否（コンテキスト行の一致）は未検証であることを本文で明示済み。
  - 連絡先メールアドレス・外部サイト URL は記載していない。
- **送信禁止確認**: 上流 `ossc-db/pg_bulkload` への投稿は未実施。人間の確認・承認後にのみ送信すること。
