# Upstream Patch Notice Follow-up Draft: powa (`powa-team/powa-archivist`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `powa-team/powa-archivist`
- **Existing Sent Notice Thread**: Issue `#166` (`open`, `ShutenOishi`) — `https://github.com/powa-team/powa-archivist/issues/166`
- **Evidence Patch in `pgextwin/build`** (extension directory confirmed as `extensions/powa/`):
  - `extensions/powa/patches/win32-pgdllexport.patch`
  - Blob SHA: `4b73b8b7c8e6f995599905b0b358d21e939ef28f` (`830` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/powa/patches/win32-pgdllexport.patch`

---

## English Draft (Follow-up Comment on Issue `#166`)

### Body

Hello `powa-archivist` maintainers,

Following up on this issue, here is the Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/powa/patches/win32-pgdllexport.patch

In `powa.c`, it updates the forward declarations of `powa_stat_user_functions` and `powa_stat_all_rel` to include `extern PGDLLEXPORT` so they match the declaration emitted by `PG_FUNCTION_INFO_V1` on MSVC:

```diff
-Datum		powa_stat_user_functions(PG_FUNCTION_ARGS);
-Datum		powa_stat_all_rel(PG_FUNCTION_ARGS);
+extern PGDLLEXPORT Datum powa_stat_user_functions(PG_FUNCTION_ARGS);
+extern PGDLLEXPORT Datum powa_stat_all_rel(PG_FUNCTION_ARGS);
```

Please feel free to use this or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`powa-archivist` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/powa/patches/win32-pgdllexport.patch

`powa.c` において、`powa_stat_user_functions` および `powa_stat_all_rel` の前方宣言に `extern PGDLLEXPORT` を付け、MSVC で `PG_FUNCTION_INFO_V1` が出力する宣言と一致させています。

```diff
-Datum		powa_stat_user_functions(PG_FUNCTION_ARGS);
-Datum		powa_stat_all_rel(PG_FUNCTION_ARGS);
+extern PGDLLEXPORT Datum powa_stat_user_functions(PG_FUNCTION_ARGS);
+extern PGDLLEXPORT Datum powa_stat_all_rel(PG_FUNCTION_ARGS);
```

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/powa-team/powa-archivist/issues/166`（既存オープン Issue `#166` へのフォローアップコメント）。
- **ディレクトリ名確認**: `pgextwin/build` 上のディレクトリ名は `extensions/powa/` で相違なし。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/powa/patches/win32-pgdllexport.patch`（blob `4b73b8b7c8e6f995599905b0b358d21e939ef28f`）の全内容と完全に一致。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否は未検証。
  - パッチコメントには `PG16+` / `C2375` の言及があるが、テスト済み PostgreSQL / MSVC バージョンは未検証のため本文では固定バージョン数値を断定していない。
  - 外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
