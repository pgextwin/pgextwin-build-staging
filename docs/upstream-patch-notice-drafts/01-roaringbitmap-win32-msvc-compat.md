# Upstream Patch Notice Draft 01: `roaringbitmap` (`ChenHuajun/pg_roaringbitmap`)

- **Status**: `DRAFT_NOT_SENT` (staging review draft only — **do NOT send upstream without maintainer approval**)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Maintainer / Sender**: Shuten Oishi (`pgextwin`, unofficial Windows x64 build distribution project)
- **Target Repository**: `ChenHuajun/pg_roaringbitmap`
- **Existing Thread**: Issue `#86` — https://github.com/ChenHuajun/pg_roaringbitmap/issues/86
  - Title: `[Info] Unofficial Windows x64 builds & compatibility notes for pg_roaringbitmap / roaringbitmap (PostgreSQL 15-19)`
  - Opened: `2026-12-28T12:47:24Z` by `ShutenOishi` (`open`, `comments: 0` at draft time)
- **Patch Reference**: `pgextwin/build` — `extensions/roaringbitmap/patches/win32-msvc-compat.patch`
  - URL: https://github.com/pgextwin/build/blob/main/extensions/roaringbitmap/patches/win32-msvc-compat.patch
  - Blob SHA: `ea0398de73ba3102602c1ce55b4dcc32b7768f52` (81 lines, 2,388 bytes)

---

## 1. English Draft Body (Follow-up Comment for Issue `#86`)

```markdown
Hello again,

As a brief follow-up to the informational note above, I would like to share the small Windows/MSVC compatibility patch we currently carry in the unofficial `pgextwin` Windows x64 builds for `roaringbitmap` (`win32-msvc-compat.patch`), in case it is useful as reference:

- **Patch**: https://github.com/pgextwin/build/blob/main/extensions/roaringbitmap/patches/win32-msvc-compat.patch

### Summary of changes (in `roaringbitmap.c`)
1. Use PostgreSQL's `PG_INT32_MIN` / `PG_INT32_MAX` instead of hardcoded `INT4_MIN` / `INT4_MAX` macros.
2. Wrap `palloc` in a `static inline void *pg_malloc(size_t size)` helper for `rb_memory_hook.malloc` (matching the existing `pg_realloc` / `pg_free` wrappers).
3. Add `extern PGDLLEXPORT` on `void _PG_init(void);` for Windows DLL symbol export under MSVC.
4. In `roaringbitmap_in`, parse integers using `int64 l` and `strtoll(ptr, &badp, 10)` (instead of `long l` and `strtol`), compare against `PG_INT32_MIN` / `PG_INT32_MAX`, and cast `(int32) l` when calling `roaring_bitmap_add`. Because `long` is 32-bit on Windows (LLP64), using `strtol` cannot distinguish out-of-range 32-bit inputs cleanly via the `l < INT4_MIN || l > INT4_MAX` check.

This is purely informational—there is no request or expectation to merge or support Windows upstream. If you ever prefer this note or patch shared differently (for example, as a separate issue or pull request), or would prefer no follow-ups, please let me know and I will gladly follow your preference.

Best regards,
Shuten Oishi
Maintainer, pgextwin (unofficial Windows x64 PostgreSQL extension builds)
```

---

## 2. 日本語訳（レビュー用）

> 再度失礼いたします。
>
> 上記の情報共有への補足として、`pgextwin` の非公式 Windows x64 ビルドで現在 `roaringbitmap` に適用している小規模な Windows/MSVC 互換パッチ（`win32-msvc-compat.patch`）を、参考情報として共有いたします。
>
> - **パッチ**: https://github.com/pgextwin/build/blob/main/extensions/roaringbitmap/patches/win32-msvc-compat.patch
>
> ### 変更内容の概要（`roaringbitmap.c`）
> 1. ハードコードされた `INT4_MIN` / `INT4_MAX` マクロの代わりに、PostgreSQL 標準の `PG_INT32_MIN` / `PG_INT32_MAX` を使用。
> 2. `rb_memory_hook.malloc` に `palloc` を直接渡す代わりに、既存の `pg_realloc` / `pg_free` と揃えた `static inline void *pg_malloc(size_t size)` ヘルパー経由に変更。
> 3. MSVC ビルドでの Windows DLL シンボル公開のため、`void _PG_init(void);` に `extern PGDLLEXPORT` を付与。
> 4. `roaringbitmap_in` 内の整数パースを `long l` + `strtol(ptr, &badp, 10)` から `int64 l` + `strtoll(ptr, &badp, 10)` に変更し、範囲チェックを `PG_INT32_MIN` / `PG_INT32_MAX` に合わせ、`roaring_bitmap_add` 呼び出し時に `(int32) l` へキャスト。Windows (LLP64) では `long` が 32 ビットのため、`strtol` では `l < INT4_MIN || l > INT4_MAX` の範囲チェックで 32 ビット境界超過を適切に判定できません。
>
> あくまで情報共有であり、上流への取り込みや Windows サポートを要求するものではありません。もし別 Issue や Pull Request 形式など別の共有方法をご希望の場合、あるいは追加連絡を控えてほしい場合はお知らせください。ご意向に従います。
>
> よろしくお願いいたします。  
> Shuten Oishi  
> `pgextwin` 維持者（PostgreSQL 拡張機能の非公式 Windows x64 ビルド配布）

---

## 3. 送信前チェック事項（Pre-send Checklist）

### 宛先・既存スレッドとの関係
- **送信先候補**: `ChenHuajun/pg_roaringbitmap` Issue `#86` への追伸コメント（`open` / `comments: 0`）。
  - **確認が必要**: メンテナとして `#86` コメントで軽く補足するか、それとも別 Issue / PR を立てたいか最終判断すること。
  - Issue `#86` 本文では「`roaringbitmap` (`1.3.0`, PostgreSQL 15-19)」として案内済みのため、コメント内では重複説明を省いている。

### 断定を避ける点・事実確認が必要な点（未確認事項）
1. **上流最新ブランチとの差分未確認**: 本ドラフト作成時点では `pgextwin/build` 側の `extensions/roaringbitmap/patches/win32-msvc-compat.patch`（`ea0398de...`）を確認済みだが、`ChenHuajun/pg_roaringbitmap` の最新 `HEAD` に同等の修正が既に入っているかどうかは **未確認**。送信前に上流最新 `roaringbitmap.c` を確認すること。
2. **「wrapper」語について**: 英文中 `pg_malloc` 説明の `wrappers` は自然な英語表現だが、承認済み16拡張公開カード向けの禁止語ルールとは別ファイルのため保持している。必要なら `helpers` に置換可。
3. **検証範囲・ビルド環境の明記有無**: 本ドラフトでは未検証の数値・MSVC バージョン・テスト結果件数を意図的に省いている。もし特定の検証結果（例: 既存ステージング検証の PG15–19 回帰結果など）を添える場合は、送信直前に一次ログから正確な値を再確認して追記すること。
4. **ライセンス・貢献規約の確認**: 本パッチ自体は小規模な互換修正だが、上流が PR を希望した場合は上流リポジトリの `CONTRIBUTING` / ライセンス条件を事前確認すること。
5. **送信操作の分離**: 本ファイルは staging ドラフトであり、上流への実送信（Issue コメント投稿／PR 作成）は人間（Shuten Oishi）の承認後に実施すること。
