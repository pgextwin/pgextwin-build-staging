# Upstream Patch Notice Draft: pllua (`msvc-export-pending-error.patch`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `pllua/pllua` (GitHub Issues)
- **Upstream Search Check**:
  - `windows OR msvc OR win32 OR pgextwin`: `total_count: 0`
  - `author:ShutenOishi`: `total_count: 0`
  - Upstream `HEAD` check (`src/pllua.h`):
    - Line `118`: `void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();`
    - Line `649`: `PGDLLEXPORT void pllua_pending_error_violation(lua_State *L);`
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pllua/patches/msvc-export-pending-error.patch`
  - Blob SHA: `ac9a3a9e49a48565c626271dd2228ea9210d2ce3` (`838` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pllua/patches/msvc-export-pending-error.patch`

---

## English Draft (GitHub Issue)

### Suggested Title

`[FYI] Windows/MSVC compatibility note: mismatched PGDLLEXPORT declarations for pllua_pending_error_violation()`

### Body

Hello `pllua` maintainers,

I maintain `pgextwin`, an unofficial Windows x64 binary distribution project for PostgreSQL extensions. This is a brief informational note—not a request to add official Windows support or to merge a patch—sharing a small compatibility fix we carry downstream in `pgextwin/build`.

In `src/pllua.h`, `pllua_pending_error_violation()` is currently declared twice with different linkage attributes:

- Line 118:
  ```c
  void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();
  ```
- Line 649:
  ```c
  PGDLLEXPORT void pllua_pending_error_violation(lua_State *L);
  ```

Our downstream patch moves `PGDLLEXPORT` onto the first declaration (keeping `pg_attribute_noreturn()`) and removes the duplicate declaration at line 649:

```diff
--- a/src/pllua.h
+++ b/src/pllua.h
@@ -115,7 +115,7 @@
 #define ASSERT_PG_CONTEXT Assert(pllua_context == PLLUA_CONTEXT_PG)
 #define ASSERT_LUA_CONTEXT Assert(pllua_context == PLLUA_CONTEXT_LUA)
 
-void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();
+PGDLLEXPORT void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();
 
 static inline pllua_context_type
 pllua_setcontext(lua_State *L, pllua_context_type newctx)
@@ -646,7 +646,6 @@
 PGDLLEXPORT int pllua_cpcall(lua_State *L, lua_CFunction func, void* arg);
 PGDLLEXPORT void pllua_pcall(lua_State *L, int nargs, int nresults, int msgh);
 PGDLLEXPORT int pllua_trampoline(lua_State *L);
-PGDLLEXPORT void pllua_pending_error_violation(lua_State *L);
```

The full patch is available here for reference:
- https://github.com/pgextwin/build/blob/main/extensions/pllua/patches/msvc-export-pending-error.patch

Please feel free to use this or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Thank you for maintaining `pllua`.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

### タイトル案

`[FYI] Windows/MSVC 互換性メモ: pllua_pending_error_violation() の PGDLLEXPORT 宣言不一致`

### 本文

`pllua` メンテナの皆様

PostgreSQL 拡張機能の非公式 Windows x64 バイナリ配布プロジェクト `pgextwin` を維持している大石です。本 Issue は公式 Windows サポートの追加やパッチの取り込みをお願いするものではなく、`pgextwin/build` 側で保持している小さな互換パッチの情報共有です。

現在 `src/pllua.h` では、`pllua_pending_error_violation()` が異なるリンケージ指定で 2 か所に宣言されています。

- 118 行目:
  ```c
  void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();
  ```
- 649 行目:
  ```c
  PGDLLEXPORT void pllua_pending_error_violation(lua_State *L);
  ```

私共のダウンストリームパッチでは、1 つ目の宣言に `PGDLLEXPORT` を追加（`pg_attribute_noreturn()` は維持）し、649 行目の重複宣言を削除しています。

```diff
--- a/src/pllua.h
+++ b/src/pllua.h
@@ -115,7 +115,7 @@
 #define ASSERT_PG_CONTEXT Assert(pllua_context == PLLUA_CONTEXT_PG)
 #define ASSERT_LUA_CONTEXT Assert(pllua_context == PLLUA_CONTEXT_LUA)
 
-void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();
+PGDLLEXPORT void pllua_pending_error_violation(lua_State *L) pg_attribute_noreturn();
 
 static inline pllua_context_type
 pllua_setcontext(lua_State *L, pllua_context_type newctx)
@@ -646,7 +646,6 @@
 PGDLLEXPORT int pllua_cpcall(lua_State *L, lua_CFunction func, void* arg);
 PGDLLEXPORT void pllua_pcall(lua_State *L, int nargs, int nresults, int msgh);
 PGDLLEXPORT int pllua_trampoline(lua_State *L);
-PGDLLEXPORT void pllua_pending_error_violation(lua_State *L);
```

パッチ全文は以下から参照できます。
- https://github.com/pgextwin/build/blob/main/extensions/pllua/patches/msvc-export-pending-error.patch

Windows/MSVC ビルドがプロジェクトの対象外であれば、そのまま無視・クローズしていただいて問題ありません。

`pllua` のメンテナンスに感謝いたします。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/pllua/pllua/issues`（新規 FYI Issue）。
- **既存スレッド・PR との重複確認**: `windows OR msvc OR win32 OR pgextwin` 検索 0 件、`author:ShutenOishi` 検索 0 件。重複スレッドなし。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pllua/patches/msvc-export-pending-error.patch`（blob `ac9a3a9e49a48565c626271dd2228ea9210d2ce3`）の全内容と完全に一致。
- **上流 `HEAD` 確認**: `pllua/pllua` の `src/pllua.h` 118 行目・649 行目に両宣言が残っていることを実体で確認済み。
- **未確認事項・断定回避**:
  - テスト済み PostgreSQL / MSVC / Lua バージョンや具体的な MSVC エラーコードは未確認のため本文に記載していない。
  - 外部連絡先メールアドレスや未検証 URL は含めていない。
- **送信禁止確認**: 上流 `pllua/pllua` への送信は未実施。人間の確認・承認後にのみ送信すること。
