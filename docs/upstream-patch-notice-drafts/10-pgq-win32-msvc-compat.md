# Upstream Patch Notice Follow-up Draft: pgq (`pgq/pgq`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `pgq/pgq`
- **Existing Sent Notice Thread**: Issue `#32` (`open`, `ShutenOishi`) — `https://github.com/pgq/pgq/issues/32`
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pgq/patches/win32-msvc-compat.patch`
  - Blob SHA: `c2d1cc5aeacc64fd940b10c1732da7917afda3e2` (`370` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pgq/patches/win32-msvc-compat.patch`

---

## English Draft (Follow-up Comment on Issue `#32`)

### Body

Hello `pgq` maintainers,

Following up on this issue, here is the one-line Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/pgq/patches/win32-msvc-compat.patch

In `lowlevel/insert_event.c`, it adds `PGDLLEXPORT` to the forward declaration of `pgq_insert_event_raw`:

```diff
-Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);
+PGDLLEXPORT Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);
 PG_FUNCTION_INFO_V1(pgq_insert_event_raw);
```

Please feel free to use this or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`pgq` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している 1 行の Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/pgq/patches/win32-msvc-compat.patch

`lowlevel/insert_event.c` において、`pgq_insert_event_raw` の前方宣言に `PGDLLEXPORT` を追加しています。

```diff
-Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);
+PGDLLEXPORT Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);
 PG_FUNCTION_INFO_V1(pgq_insert_event_raw);
```

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/pgq/pgq/issues/32`（既存オープン Issue `#32` へのフォローアップコメント）。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pgq/patches/win32-msvc-compat.patch`（blob `c2d1cc5aeacc64fd940b10c1732da7917afda3e2`）の全内容と完全に一致。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否は未検証。
  - テスト済み PostgreSQL / MSVC バージョン・外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
