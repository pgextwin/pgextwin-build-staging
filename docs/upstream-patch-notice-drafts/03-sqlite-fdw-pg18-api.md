# Upstream Patch Notice Draft 03: `sqlite_fdw` (`pgspider/sqlite_fdw`)

- **Status**: `DRAFT_NOT_SENT` (staging review draft only — **do NOT send upstream without owner approval**)
- **Target Repository**: `pgspider/sqlite_fdw` (Issues)
- **Existing Upstream Threads**:
  - Issue `#117` (`open`, `comments: 5`, opened `2025-08-04T14:43:28Z` by `devrimgunduz`): `PostgreSQL 18 support` — https://github.com/pgspider/sqlite_fdw/issues/117
  - PR `#118` (`open`, `comments: 2`, opened `2026-06-29T12:25:52Z` by `devrimgunduz`): `Add PostgreSQL 18 and 19 support to sqlite_fdw` — https://github.com/pgspider/sqlite_fdw/pull/118
- **Patch Reference**: `pgextwin/build` — `extensions/sqlite_fdw/patches/pg18-api.patch`
  - URL: https://github.com/pgextwin/build/blob/main/extensions/sqlite_fdw/patches/pg18-api.patch
  - Blob SHA: `1b578a577cc3a5a39bf0647e89897e568535d468` (137 lines, 4,671 bytes)

---

## 1. English Draft (Reference Comment for Issue `#117`)

```markdown
Hello `sqlite_fdw` maintainers and contributors,

Thank you for maintaining `pgspider/sqlite_fdw` and for the ongoing PostgreSQL 18 discussion here (and in PR #118). I maintain `pgextwin` (an unofficial Windows x64 build distribution project for PostgreSQL extensions). Purely as an additional reference point, here is the minimal PostgreSQL 18 API compatibility patch we currently carry in our builds:

- **Patch**: https://github.com/pgextwin/build/blob/main/extensions/sqlite_fdw/patches/pg18-api.patch

### Summary of changes (`deparse.c` / `sqlite_fdw.c`)
1. **`deparse.c`**: Switch `get_opfamily_member(..., pathkey->pk_strategy)` to `get_opfamily_member_for_cmptype(..., pathkey->pk_cmptype)`, update the corresponding `elog` argument, and replace `pathkey->pk_strategy == BTLessStrategyNumber` checks with `pathkey->pk_cmptype == COMPARE_LT`.
2. **`sqlite_fdw.c`**:
   - Add `#include "commands/explain_state.h"`.
   - Pass the `width` argument to `create_foreignscan_path()` call sites (`rel->reltarget->width` / `baserel->reltarget->width` / `width`).
   - Pass the additional PostgreSQL 18 argument (`0`) to `cost_sort()`.
   - Move the `#if PG_VERSION_NUM >= 150000` directive around the `fscan->fdw_private = list_make4(...)` assignment so both branches compile cleanly without splitting the macro invocation across `#if`/`#else`.

Note that this patch targets PostgreSQL 18 directly without `PG_VERSION_NUM >= 180000` guards in `deparse.c`/`sqlite_fdw.c`, so if you decide to merge changes upstream, PR #118 or version-guarded equivalents will likely be more suitable for multi-version compatibility.

This note is strictly informational—there is no request or expectation to merge our patch or support Windows upstream. If you prefer not to have unofficial Windows build references posted here, please let me know and I will respect that promptly.

Best regards,
Shuten Oishi
Maintainer, pgextwin (unofficial Windows x64 PostgreSQL extension builds)
```

---

## 2. 日本語訳（レビュー用）

> `sqlite_fdw` メンテナおよびコントリビューターの皆様
>
> `pgspider/sqlite_fdw` の継続的なメンテナンス、および本 Issue（ならびに PR `#118`）での PostgreSQL 18 対応のご議論ありがとうございます。PostgreSQL 拡張機能の非公式 Windows x64 ビルドを配布している `pgextwin` を維持している Shuten Oishi と申します。あくまで追加の参考情報として、現在 `pgextwin` のビルドで適用している最小限の PostgreSQL 18 API 互換パッチを共有いたします。
>
> - **パッチ**: https://github.com/pgextwin/build/blob/main/extensions/sqlite_fdw/patches/pg18-api.patch
>
> ### 変更内容の概要（`deparse.c` / `sqlite_fdw.c`）
> 1. **`deparse.c`**: `get_opfamily_member(..., pathkey->pk_strategy)` を `get_opfamily_member_for_cmptype(..., pathkey->pk_cmptype)` へ変更し、関連する `elog` 引数を更新するとともに、`pathkey->pk_strategy == BTLessStrategyNumber` の比較を `pathkey->pk_cmptype == COMPARE_LT` へ変更。
> 2. **`sqlite_fdw.c`**:
>    - `#include "commands/explain_state.h"` を追加。
>    - `create_foreignscan_path()` の各呼び出し箇所に `width` 引数（`rel->reltarget->width` / `baserel->reltarget->width` / `width`）を追加。
>    - `cost_sort()` 呼び出しに追加引数（`0`）を補完。
>    - `fscan->fdw_private = list_make4(...)` の `#if PG_VERSION_NUM >= 150000` ガードを代入文ごと囲む形へ移動し、マクロ呼び出しが `#if`/`#else` で分断されないよう整理。
>
> なお、本パッチは PostgreSQL 18 を直接対象としており、`deparse.c` / `sqlite_fdw.c` 内に `PG_VERSION_NUM >= 180000` のバージョンガードを含んでいないため、上流で取り込む場合は PR `#118` やバージョンガード付きの実装の方が複数バージョン互換の面で適切と考えられます。
>
> 本連絡はあくまで情報共有であり、上流へのマージや Windows サポートを要求するものではありません。非公式 Windows ビルドに関する言及を希望されない場合はお知らせください。速やかに尊重いたします。
>
> よろしくお願いいたします。  
> Shuten Oishi  
> `pgextwin` 維持者（PostgreSQL 拡張機能の非公式 Windows x64 ビルド配布）

---

## 3. 送信前チェック事項（Pre-send Checklist）

### 宛先・既存スレッド確認
- **推奨送信先**: 既存 Issue `#117`（`PostgreSQL 18 support`、`open`）への参考コメント（新規 Issue を立てると `#117` と重複するため非推奨）。
- **PR `#118` との重複注意**: `devrimgunduz` 氏による PR `#118`（`Add PostgreSQL 18 and 19 support to sqlite_fdw`）が既に open 状態のため、本文では PR `#118` を尊重し、競合提案ではなく参考情報として位置づけている。

### 断定を避ける点・事実確認が必要な点（未確認事項）
1. **PR `#118` との差分未確認**: 本ドラフト作成時点では `pgextwin/build` の `pg18-api.patch`（`1b578a577cc3a5a39bf0647e89897e568535d468`）を確認済みだが、PR `#118` の最新差分にどの修正が含まれているか（特に `list_make4` 前の `#if` 移動など）は **未確認**。送信前に `#118` の diff を一読して重複を整理すること。
2. **`cost_sort()` の第4引数（`0`）の意味**: パッチ本文には引数名コメントがないため、ドラフト内では `input_disabled_nodes` として言及する前に **PostgreSQL 18 ヘッダの正確な仮引数名** を確認すること（未確認なら単に `an additional argument (0)` へ表現を緩めるのが安全）。
3. **未検証の環境値・テスト結果の除外**: MSVC バージョン・テスト結果件数・固定数値閾値は含めていない。追記する場合は一次ログから再確認すること。
4. **送信操作の分離**: 本ファイルは staging ドラフトであり、上流への実送信（Issue `#117` コメント投稿）はオーナー承認後に実施すること。
