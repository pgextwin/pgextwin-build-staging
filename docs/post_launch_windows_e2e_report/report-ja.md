# 公開直後外部検証結果報告: Windows 新規インストール E2E（JA）

- **実施日**: `2026-12-28`（JST）
- **実行環境**: Linux `x86_64`（`6.12.105+`）— **Windows x64 実機なし**
- **Windows 実機 E2E 状態**: **Windows x64 実機での実行待ち（`0/1` 維持）**
- **未ログイン代替実測状態**: **PASS**

## 1. Windows 実機利用可否の明記

本実行環境は Linux `x86_64` であり、Windows 実機・Wine・.NET ランタイムがいずれも利用できないため、`pgextwin.exe` のネイティブ実行（`list` / `download` / `verify`）および Windows 版 PostgreSQL 実環境への配置・`CREATE EXTENSION` 確認は実施していません。未実施項目を成功扱いせず、Windows 実機 E2E 内訳は **0/1 維持** と明記し、公開経路で実施可能な未ログイン代替実測（取得バイト・SHA-256 照合・Sigstore 署名検証・ZIP 展開レイアウト確認）の結果を以下に記録します。

## 2. 未ログイン公開経路の実測値

| 対象 | 公開 URL | HTTP | バイト数 | 実測 SHA-256 | 判定 |
| --- | --- | --- | --- | --- | --- |
| CLI バイナリ（`cli-v1.0.0`） | `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe` | `200` | `9,881,600` | `c83dbc86efda9b4ec965127f636fbdaff1ee578eec33d05376ac1736d17f8233` | PASS（PE32+ `0x8664`、`SHA256SUMS.txt` と一致） |
| CLI チェックサム | `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/SHA256SUMS.txt` | `200` | `368` | `d9948afd0001a8bb8386f36eaa0d7a648f1d7933103b14e291564bbf0e41dd48` | PASS |
| 署名 feed 固定 URL | `https://pgextwin.github.io/catalog/feed/v1/current.json` | `200` | `1,421,486` | `f887ec27d5080432125db6311b227439c3fae522080116127c90ebc1ae3fa09b` | PASS（`pgextwin.catalog.envelope/v1`） |
| 展開済み feed 本文（`catalog-latest.json`） | `current.json` 内 `feedBytesBase64` | — | `1,058,094` | `dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda` | PASS（DSSE subject digest と一致） |
| 代表 central パッケージ（`vector` PG17 x64） | `https://github.com/pgextwin/build/releases/download/vector/v1.0.0-windows.1/vector-v1.0.0-pg17-windows-x64.zip` | `200` | `123,574` | `b123198dd1f56d54359d6e197aba258e2aa96d87866a11613eea1f2a0e26726b` | PASS（feed 記載の `sha256`・`bytes` と一致） |

## 3. 署名検証・代替 `list` / `download` / `verify` / 配置構成確認

- **feed 署名検証（Sigstore v0.3）**: `application/vnd.dev.sigstore.bundle.v0.3+json`（`application/vnd.in-toto+json`）。同梱 Fulcio X.509 証明書に対する DSSE PAE の `ECDSA(SHA-256)` 暗号検証は **PASS**。証明書 SAN は `https://github.com/pgextwin/catalog/.github/workflows/cli-signed-catalog-feed.yml@refs/heads/main`、DSSE subject digest は `catalog-latest.json` の実測 SHA-256 と完全一致しました。
- **`list`（代替実測）**: 検証済み feed 総件数 **318件**（`central: 296` / `external: 19` / `standalone: 3`、`x64: 317` / `x86: 1`）。`--origin central --pg 17 --arch x64` 相当は **61件**。
- **`download`（代替実測）**: `vector-v1.0.0-pg17-windows-x64.zip` を未ログイン HTTP `200` で取得（`123,574` B）。
- **`verify`・配置構成確認（代替実測）**: 署名済み feed 記載の SHA-256 と完全一致。ZIP CRC 検証（`testzip()`）は `None`（PASS）、全 **51エントリ** に `lib/vector.dll`・`share/extension/vector.control`・`share/extension/vector--1.0.0.sql`・アップグレード SQL 群・`LICENSE`・`PACKAGE-INFO.json`・`central-signed-main-intent.json` が揃っていることを確認しました。

## 4. Windows x64 実機で残る確認手順（`0/1 → 1/1` 完了条件）

1. クリーンな Windows x64 実機で `pgextwin.exe --version`、`pgextwin.exe list --origin central --pg 17 --arch x64`、`pgextwin.exe download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-verify\pg17_x64_run01`、`pgextwin.exe verify C:\pgextwin-verify\pg17_x64_run01` を実行する。
2. 展開した `lib/`・`share/extension/` を Windows 版 PostgreSQL 17 へ配置し、`CREATE EXTENSION vector;` の成功を確認する。
