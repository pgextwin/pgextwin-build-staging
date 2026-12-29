# Upstream Patch Notice Draft 02: `pg_stat_kcache` (`powa-team/pg_stat_kcache`)

- **Status**: `DRAFT_NOT_SENT` (staging review draft only — **do NOT send upstream without owner approval**)
- **Target Repository**: `powa-team/pg_stat_kcache` (Issues)
- **Existing Upstream Threads**: At draft time, GitHub issue search on `powa-team/pg_stat_kcache` for `windows`, `pgextwin`, and `GetProcessIoCounters` returned `0` results (open issues seen: `#77` schedstat support, PR `#39`, `#21`).
- **Patch Reference**: `pgextwin/build` — `extensions/pg_stat_kcache/patches/pg_stat_kcache-win32-io.patch`
  - URL: https://github.com/pgextwin/build/blob/main/extensions/pg_stat_kcache/patches/pg_stat_kcache-win32-io.patch
  - Blob SHA: `4c43862203a5f496871d980c12a4f3a951e0d2859` (230 lines, 7,215 bytes)

---

## 1. English Draft (New Informational / Proposal Issue)

**Suggested Title**:
`[Info / Proposal] Optional Windows I/O counters via GetProcessIoCounters()`

**Body**:

```markdown
Hello `pg_stat_kcache` maintainers,

Thank you for maintaining `powa-team/pg_stat_kcache`. I maintain `pgextwin` (an unofficial Windows x64 build distribution project for PostgreSQL extensions) and would like to share a Windows compatibility patch we currently carry, purely as informational context and an optional proposal:

- **Patch**: https://github.com/pgextwin/build/blob/main/extensions/pg_stat_kcache/patches/pg_stat_kcache-win32-io.patch

### Why this patch exists
On Windows (`defined(WIN32) && !defined(HAVE_GETRUSAGE)`), PostgreSQL's `getrusage()` stub only supplies user/system CPU time, so `reads` and `writes` are otherwise reported as `NULL`. The patch adds a `PGSK_WIN32_IO_COUNTERS` guard using `GetProcessIoCounters(GetCurrentProcess(), ...)` to populate `reads` and `writes` without requiring elevated privileges.

### Summary of changes (`pg_stat_kcache.h` / `pg_stat_kcache.c`)
1. Guard Windows I/O counter collection under `#if defined(WIN32) && !defined(HAVE_GETRUSAGE)` (`PGSK_WIN32_IO_COUNTERS`).
2. Snapshot `IO_COUNTERS` before and after planning (`PGSK_PLAN`) and execution (`PGSK_EXEC`), storing deltas of `ReadTransferCount` / `WriteTransferCount`. If `GetProcessIoCounters()` fails, the snapshot is zeroed so it reports `0` instead of uninitialized memory.
3. Because `GetProcessIoCounters()` already reports bytes, skip multiplying by `RUSAGE_BLOCK_SIZE` on Windows.
4. Keep the remaining `getrusage`-only counters (`minflts`, `majflts`, `nswaps`, `msgsnds`, `msgrcvs`, `nsignals`, `nvcsws`, `nivcsws`) as `NULL` on Windows.
5. Bump `PGSK_FILE_HEADER` under `PGSK_WIN32_IO_COUNTERS` (`0x20240914` → `0x20240915`) to distinguish the Windows stats file format.
6. Export `pgsk_counters_hook` with `PGDLLEXPORT` when building the extension under MSVC (`PGSK_BUILDING_EXTENSION`), keeping `PGDLLIMPORT` for external callers.

### Important semantic caveat
The Windows counters measure **process-wide I/O transfer bytes** (file, pipe, and device I/O, including reads served from the OS cache), rather than physical block-device I/O like Linux `ru_inblock` / `ru_oublock`. We explicitly note this caveat in our patch comments so users do not treat Windows and Linux figures as strictly identical.

### No expectation of upstream adoption
This note is strictly informational—there is no request or expectation to merge this patch or add Windows support upstream. If you think this approach (or a subset such as the `PGDLLEXPORT` hook fix) is useful, I would be happy to discuss or adjust it according to your preferences (for example, opening a PR or documenting the semantic difference). If you prefer not to have unofficial Windows builds or patches proposed here, please let me know and I will respect that promptly.

Best regards,
Shuten Oishi
Maintainer, pgextwin (unofficial Windows x64 PostgreSQL extension builds)
```

---

## 2. 日本語訳（レビュー用）

**推奨タイトル**:
`[Info / Proposal] Optional Windows I/O counters via GetProcessIoCounters()`（`GetProcessIoCounters()` を用いた任意の Windows I/O カウンタ実装について）

> `pg_stat_kcache` メンテナの皆様
>
> `powa-team/pg_stat_kcache` の継続的なメンテナンスありがとうございます。PostgreSQL 拡張機能の非公式 Windows x64 ビルドを配布している `pgextwin` を維持している Shuten Oishi と申します。現在 `pgextwin` で適用している Windows 互換パッチについて、情報共有および任意の提案としてお知らせいたします。
>
> - **パッチ**: https://github.com/pgextwin/build/blob/main/extensions/pg_stat_kcache/patches/pg_stat_kcache-win32-io.patch
>
> ### パッチの背景
> Windows（`defined(WIN32) && !defined(HAVE_GETRUSAGE)`）では、PostgreSQL の `getrusage()` スタブがユーザー／システム CPU 時間のみを返すため、`reads` と `writes` が `NULL` になります。本パッチでは `PGSK_WIN32_IO_COUNTERS` ガードの下で `GetProcessIoCounters(GetCurrentProcess(), ...)` を用い、管理者権限を必要とせず `reads` と `writes` を取得できるようにしています。
>
> ### 変更内容の概要（`pg_stat_kcache.h` / `pg_stat_kcache.c`）
> 1. `#if defined(WIN32) && !defined(HAVE_GETRUSAGE)`（`PGSK_WIN32_IO_COUNTERS`）で Windows 向け I/O カウンタ取得を有効化。
> 2. プランニング（`PGSK_PLAN`）および実行（`PGSK_EXEC`）の前後で `IO_COUNTERS` を取得し、`ReadTransferCount` / `WriteTransferCount` の差分を格納。`GetProcessIoCounters()` 失敗時は未初期化値を避けるためスナップショットをゼロ化（`0` を報告）。
> 3. `GetProcessIoCounters()` の値はすでにバイト単位であるため、Windows では `RUSAGE_BLOCK_SIZE` の乗算をスキップ。
> 4. その他の `getrusage` 専用カウンタ（`minflts`, `majflts`, `nswaps`, `msgsnds`, `msgrcvs`, `nsignals`, `nvcsws`, `nivcsws`）は Windows では引き続き `NULL`。
> 5. Windows 側の統計ファイル形式を区別するため、`PGSK_WIN32_IO_COUNTERS` 有効時に `PGSK_FILE_HEADER` を `0x20240914` → `0x20240915` に変更。
> 6. MSVC ビルド向けに、拡張本体ビルド時（`PGSK_BUILDING_EXTENSION`）に `pgsk_counters_hook` を `PGDLLEXPORT` でエクスポートし、外部参照側は `PGDLLIMPORT` を維持。
>
> ### 意味上の重要な注意点
> Windows のカウンタは Linux の `ru_inblock` / `ru_oublock` のような物理ブロックデバイス I/O ではなく、**プロセス全体の I/O 転送バイト数**（ファイル・パイプ・デバイス I/O、OS キャッシュからの読込を含む）を計測します。Linux と Windows の数値を厳密に同一視しないよう、パッチコメントでもこの差異を明記しています。
>
> ### 上流取り込みの要求ではありません
> あくまで情報共有であり、上流へのマージや Windows サポートを要求するものではありません。もしこのアプローチ（または `PGDLLEXPORT` フック修正などの一部）が有用そうであれば、PR 提出やドキュメント補足などご希望の形に合わせて対応いたします。非公式 Windows ビルドやパッチ提案を希望されない場合はお知らせください。速やかに尊重いたします。
>
> よろしくお願いいたします。  
> Shuten Oishi  
> `pgextwin` 維持者（PostgreSQL 拡張機能の非公式 Windows x64 ビルド配布）

---

## 3. 送信前チェック事項（Pre-send Checklist）

### 宛先・既存スレッド確認
- **宛先**: `powa-team/pg_stat_kcache` Issues（新規 Issue 作成を想定）。
- **既存スレッド照合結果**: GitHub 検索（`windows` / `pgextwin` / `GetProcessIoCounters`）では **0件**。送信直前にも同名の案内 Issue が別レーンで新規作成されていないか再確認すること。

### 断定を避ける点・事実確認が必要な点（未確認事項）
1. **上流最新 `HEAD` の状況未確認**: 本ドラフトは `pgextwin/build` の `pg_stat_kcache-win32-io.patch`（`4c43862203a5f496871d980c12a4f3a951e0d2859`）を一次根拠としているが、`powa-team/pg_stat_kcache` 最新 `HEAD` で `PGSK_FILE_HEADER` や `pgsk_counters_hook` 周辺コードが同一か送信前に確認すること。
2. **「意味差異の扱い」について**: Linux 物理ブロック I/O と Windows `GetProcessIoCounters()` のセマンティクス差があるため、上流メンテナが「別カラム化」または「`NULL` 維持」を好む可能性がある。本文では断定せず提案・相談トーンに留めている。
3. **未検証の環境値・テスト結果の除外**: テスト実行環境・MSVC バージョン・PostgreSQL バージョン別検証件数・固定数値閾値は含めていない。追記する場合は送信直前に一次ログで再確認すること。
4. **送信操作の分離**: 本ファイルは staging ドラフトであり、上流への実送信（Issue 作成／PR 作成）はオーナー承認後に実施すること。
