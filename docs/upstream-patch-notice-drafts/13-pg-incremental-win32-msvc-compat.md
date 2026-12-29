# Upstream Patch Notice Follow-up Draft: pg_incremental (`CrunchyData/pg_incremental`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `CrunchyData/pg_incremental`
- **Existing Sent Notice Thread**: Issue `#13` (`open`, `ShutenOishi`) — `https://github.com/CrunchyData/pg_incremental/issues/13`
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pg_incremental/patches/win32-msvc-compat.patch`
  - Blob SHA: `b8977096ea034f853ae678a6db12c9ecdd8deedf` (`238` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pg_incremental/patches/win32-msvc-compat.patch`

---

## English Draft (Follow-up Comment on Issue `#13`)

### Body

Hello `pg_incremental` maintainers,

Following up on this issue, here is the one-line Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/pg_incremental/patches/win32-msvc-compat.patch

In `src/init.c`, it adds `extern PGDLLEXPORT` to the declaration of `_PG_init`:

```diff
-void		_PG_init(void);
+extern PGDLLEXPORT void _PG_init(void);
```

Please feel free to use this or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`pg_incremental` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している 1 行の Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/pg_incremental/patches/win32-msvc-compat.patch

`src/init.c` において、`_PG_init` の宣言に `extern PGDLLEXPORT` を追加しています。

```diff
-void		_PG_init(void);
+extern PGDLLEXPORT void _PG_init(void);
```

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/CrunchyData/pg_incremental/issues/13`（既存オープン Issue `#13` へのフォローアップコメント）。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pg_incremental/patches/win32-msvc-compat.patch`（blob `b8977096ea034f853ae678a6db12c9ecdd8deedf`）の全内容と完全に一致。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否は未検証。
  - テスト済み PostgreSQL / MSVC バージョン・外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
