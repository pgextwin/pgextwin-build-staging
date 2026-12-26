# NOTICE 診断22枠 SPDX linkage 証跡・直接適用入力パック（0/22 → 22/22 決定論的解決・#664契約検証済み）

- **対象**: PR `#810` / `#815` の private `BUILD_COMPARE` 診断22枠（`http|15..19`, `pg_cron|15..18`, `pg_hint_plan|17..19`, `pg_tle|15..19`, `roaringbitmap|15..19`）
- **到達結果**:
  - **SPDX linkage 直接適用入力・決定論的解決**: **22/22（0/22 → 22/22、+22枠）** — 全22枠の実 `unsigned-inner.zip`・`readback.json`・`PACKAGE-INFO.json`・`PACKAGE-INFO.txt`・PR `#815` `diagnostic-22.json` を byte-exact 照合し、不足していた標準 `package`（`name`/`platform`/`architecture`）および `upstream`（`version`/`commit`）オブジェクトを捏造ゼロで確定。
  - **未改変 PR `#664` `verify_checksum_and_spdx` 契約検証**: 標準オブジェクトを付与した `PACKAGE-INFO.json`＋同一ZIP SHA-256結合 SPDX root で **22/22 PASS**（`sha256SidecarOk=true`, `sbomSidecarLinked=true`）を確認。
  - **未変更の既存診断ZIPそのものに対する厳格 `#664` 判定**: **0/22 維持**（既存 `unsigned-inner.zip` 内の `PACKAGE-INFO.json` バイト列を改変すると ZIP SHA-256 が変わるため、実ZIP改変は行わず明確に区別）。
- **ガバナンス**: 正式NOTICE閉包 `0/83`・正式結合 `0/296` 維持。検証器無改変・正式収録・公開・署名・マージ・dispatch なし。

## 1. 重複確認結果
- PR `#810`・`#815`・`#817`・`#819`・`#820`・`#821` およびリモートブランチを確認。独立ディレクトリ `docs/notice-22-diagnostic-spdx-linkage-evidence-v1/` と新規ブランチで重複 0 件。

## 2. 全22枠 決定論的 SPDX linkage 照合一覧（22/22）

| slot | Run ID | `upstream.version` | `unsigned-inner.zip` SHA-256 | PR #815 `spdxSha256` | `#664` 契約検証 |
|---|---|---|---|---|---|
| `http|15` | `51852560551` | `1.7.2` | `bd302739c3ab9c...` | `6e40ad239e6ab9...` | PASS (22/22) |
| `http|16` | `51851881085` | `1.7.2` | `c2527f8603c092...` | `f6c65e0eb53d07...` | PASS (22/22) |
| `http|17` | `51852925980` | `1.7.2` | `eb5f03604c0b9e...` | `7cc4d032aa191e...` | PASS (22/22) |
| `http|18` | `51853190675` | `1.7.2` | `6edca7858f1c36...` | `5b3e22da28d5d2...` | PASS (22/22) |
| `http|19` | `51853437762` | `1.7.2` | `913faba4574d39...` | `055466b8c3485e...` | PASS (22/22) |
| `pg_cron|15` | `51829857526` | `1.6.8` | `7ffe110c727147...` | `44fb0956bab26e...` | PASS (22/22) |
| `pg_cron|16` | `51828331539` | `1.6.8` | `366537b5c84328...` | `fe8e095c16535b...` | PASS (22/22) |
| `pg_cron|17` | `51830025571` | `1.6.8` | `cd3a756e7549df...` | `286a1a6093d751...` | PASS (22/22) |
| `pg_cron|18` | `51830167802` | `1.6.8` | `f8ca85084584a3...` | `8df4da60e3a68b...` | PASS (22/22) |
| `pg_hint_plan|17` | `51853965589` | `1.7.2` | `d7c022a28e5d4f...` | `9b42ff64820476...` | PASS (22/22) |
| `pg_hint_plan|18` | `51854180479` | `1.8.1` | `7babe9ad45a3cb...` | `0fe4bd51bbb529...` | PASS (22/22) |
| `pg_hint_plan|19` | `51854802092` | `1.9.0` | `b9e72c6ed72a38...` | `416fa1a738ce3c...` | PASS (22/22) |
| `pg_tle|15` | `51822819668` | `1.5.3` | `16c3f7d0072b56...` | `939a666a710737...` | PASS (22/22) |
| `pg_tle|16` | `51824406802` | `1.5.3` | `83c867a42fbb02...` | `cbab1771c5c36f...` | PASS (22/22) |
| `pg_tle|17` | `51821159116` | `1.5.3` | `87bc728398abc7...` | `6a5170652c21a2...` | PASS (22/22) |
| `pg_tle|18` | `51824663732` | `1.5.3` | `08513f7e816a43...` | `169f38bacead4b...` | PASS (22/22) |
| `pg_tle|19` | `51822115375` | `1.5.3` | `0568845a8df6b6...` | `0ac0ad77cfcd68...` | PASS (22/22) |
| `roaringbitmap|15` | `51840450218` | `1.3.0` | `43a75b78c836d4...` | `97584064a09210...` | PASS (22/22) |
| `roaringbitmap|16` | `51840268739` | `1.3.0` | `92187e95acd1bf...` | `edae0f774738c4...` | PASS (22/22) |
| `roaringbitmap|17` | `51840623925` | `1.3.0` | `31a8fd6a915c28...` | `672c2a1b113816...` | PASS (22/22) |
| `roaringbitmap|18` | `51840795676` | `1.3.0` | `c6c1d77f1d00cb...` | `6f833ea3fefbfd...` | PASS (22/22) |
| `roaringbitmap|19` | `51840979332` | `1.3.0` | `f4a45753b0243f...` | `8946ecda0b2116...` | PASS (22/22) |

## 3. 実ZIP側で厳格 `#664` 22/22 PASS とするための残存不足入力
1. **`SUP-SPDX22-1`（dot 担当 / Muse 単独不可）**: `pgextwin/private-prep` の `build/scripts/invoke-final-private-diagnostic.ps1`（236〜239行目）および最終 producer パッケージャで、`PACKAGE-INFO.json` に標準 `package`（`name`, `platform="windows"`, `architecture="x64"`）と `upstream`（`version`, `commit`）を埋め込み、同一ZIPから `.zip.sha256` と `.spdx.json`（Syft 1.54.1、`supplier="Organization: pgextwin"`、単一 SHA256 一致）を生成すること。
2. **`SUP-SPDX22-2`（Muse 供給可能・`SUP-SPDX22-1` 適用後）**: 修正適用後の22枠三点セット（ZIP + `.zip.sha256` + `.spdx.json`）の再生成・回収。
