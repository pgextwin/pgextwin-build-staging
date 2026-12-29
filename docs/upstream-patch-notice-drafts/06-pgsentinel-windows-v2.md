# Upstream Patch Notice Draft: pgsentinel (`windows-v2.patch`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `pgsentinel/pgsentinel` (GitHub Issues)
- **Upstream Search Check** (`windows OR msvc OR win32 OR pgextwin`):
  - `total_count: 0` (no open or closed matching issues/PRs found at check time)
  - Upstream `HEAD` check: `src/get_parsedinfo.c` line 30 still contains `Datum get_parsedinfo(PG_FUNCTION_ARGS);` directly before `PG_FUNCTION_INFO_V1(get_parsedinfo);`.
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pgsentinel/patches/windows-v2.patch`
  - Blob SHA: `f925b2a30d476ddcd9b3e168523ca0fe43680e05` (`363` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pgsentinel/patches/windows-v2.patch`

---

## English Draft (GitHub Issue)

### Suggested Title

`[FYI] Windows/MSVC compatibility note: redundant forward declaration before PG_FUNCTION_INFO_V1(get_parsedinfo)`

### Body

Hello `pgsentinel` maintainers,

I maintain `pgextwin`, an unofficial Windows x64 binary distribution project for PostgreSQL extensions. This is a brief informational note—not a request to add official Windows support or to merge a patch—sharing a one-line compatibility patch we carry downstream in `pgextwin/build`.

In `src/get_parsedinfo.c`, there is currently a forward declaration right before `PG_FUNCTION_INFO_V1(get_parsedinfo);`:

```c
Datum get_parsedinfo(PG_FUNCTION_ARGS);
PG_FUNCTION_INFO_V1(get_parsedinfo);
```

Removing the redundant forward declaration resolves the downstream Windows/MSVC build issue we encountered with this file:

```diff
-Datum get_parsedinfo(PG_FUNCTION_ARGS);
 PG_FUNCTION_INFO_V1(get_parsedinfo);
```

The full patch is available here for reference:
- https://github.com/pgextwin/build/blob/main/extensions/pgsentinel/patches/windows-v2.patch

Please feel free to disregard or close this issue if Windows/MSVC builds are outside the project's scope.

Thank you for maintaining `pgsentinel`.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

### タイトル案

`[FYI] Windows/MSVC 互換性メモ: PG_FUNCTION_INFO_V1(get_parsedinfo) 直前の重複する前方宣言`

### 本文

`pgsentinel` メンテナの皆様

PostgreSQL 拡張機能の非公式 Windows x64 バイナリ配布プロジェクト `pgextwin` を維持している大石です。本 Issue は公式 Windows サポートの追加やパッチの取り込みをお願いするものではなく、`pgextwin/build` 側で保持している 1 行の互換パッチの情報共有です。

現在 `src/get_parsedinfo.c` には、`PG_FUNCTION_INFO_V1(get_parsedinfo);` の直前に以下の前方宣言があります。

```c
Datum get_parsedinfo(PG_FUNCTION_ARGS);
PG_FUNCTION_INFO_V1(get_parsedinfo);
```

この冗長な前方宣言を削除することで、`pgextwin` の Windows/MSVC ビルドで発生していた該当箇所の問題を解消しています。

```diff
-Datum get_parsedinfo(PG_FUNCTION_ARGS);
 PG_FUNCTION_INFO_V1(get_parsedinfo);
```

パッチ全文は以下から参照できます。
- https://github.com/pgextwin/build/blob/main/extensions/pgsentinel/patches/windows-v2.patch

Windows/MSVC ビルドがプロジェクトの対象外であれば、そのまま無視・クローズしていただいて問題ありません。

`pgsentinel` のメンテナンスに感謝いたします。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/pgsentinel/pgsentinel/issues`（新規 FYI Issue）。
- **既存スレッド・PR との重複確認**: `windows OR msvc OR win32 OR pgextwin` 検索で 0 件。重複スレッドは確認されず。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pgsentinel/patches/windows-v2.patch`（blob `f925b2a30d476ddcd9b3e168523ca0fe43680e05`）の実体と完全に一致。
- **上流 `HEAD` 確認**: `src/get_parsedinfo.c` の 30 行目に `Datum get_parsedinfo(PG_FUNCTION_ARGS);` が残っていることを実体で確認済み。
- **未確認事項・断定回避**:
  - テスト済み PostgreSQL バージョン / MSVC バージョンや具体的なコンパイルエラー文言（エラーコード等）は手元ログで再確認していないため本文で断定せず、「the downstream Windows/MSVC build issue we encountered with this file」と控えめに表現済み。
  - 外部連絡先メールアドレスや未検証 URL は含めていない。
- **送信禁止確認**: 上流 `pgsentinel/pgsentinel` への送信は未実施。人間の確認・承認後にのみ送信すること。
