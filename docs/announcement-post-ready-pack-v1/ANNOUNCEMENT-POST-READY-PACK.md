# 公開告知 最終投稿パック（承認後即実行用・実投稿未実施）

- **進捗位置づけ**: 告知投稿即実行入力 `1/1 件`（実投稿・上流送信・マージ・署名・設定変更はすべて未実施）
- **文面正本**: staging draft PR `#1731`（HEAD `307f6dabfafe3f339adae41e7dea59f6c6c25d75`）
- **実地確認対象**: `pgextwin/catalog` GitHub Discussions（2026-12-28 GraphQL / HTTP 200 実測）

---

## 1. `pgextwin/catalog` GitHub Discussions 実地確認結果と投稿先カテゴリ確定

`pgextwin/catalog` に対して読み取り専用の GraphQL 実測を実施し、Discussions が有効であることを確認しました（カテゴリ新規作成・設定変更は一切行っていません）。

- **リポジトリ**: `pgextwin/catalog`
- **Discussions 有効状態 (`hasDiscussionsEnabled`)**: `true`
- **Discussions URL**: https://github.com/pgextwin/catalog/discussions（HTTP 200 確認済み）
- **既存 Discussion 件数**: `0 件`
- **確定した投稿先カテゴリ（1 件）**: **`Announcements`**（slug: `announcements` / 説明: `Updates from maintainers`）

### 利用可能なカテゴリ一覧（実測 6 件）

| カテゴリ名 (`name`) | slug | 説明 (`description`) | Q&A 回答可 (`isAnswerable`) | 今回の扱い |
| --- | --- | --- | --- | --- |
| **Announcements** | `announcements` | Updates from maintainers | `false` | **投稿先に確定** |
| General | `general` | Chat about anything and everything here | `false` | 対象外 |
| Ideas | `ideas` | Share ideas for new features | `false` | 対象外 |
| Polls | `polls` | Take a vote from the community | `false` | 対象外 |
| Q&A | `q-a` | Ask the community for help | `true` | 対象外 |
| Show and tell | `show-and-tell` | Show off something you've made | `false` | 対象外 |

---

## 2. 投稿順序・間隔・投稿後記録チェック欄

### 投稿順序と間隔
1. **Step 1 — GitHub Discussions（`pgextwin/catalog` / カテゴリ: `Announcements`）**: まず日本語版・英語版の公開告知を投稿し、詳細案内と全リンクの公式着地先を確定する。
2. **Step 2 — X（日本語）**: オーナー選択に従い「単発版」または「3 連スレッド版」を投稿する。
3. **Step 3 — X（英語）**: Step 2 の投稿完了から **15〜30 分以上**空けて、「単発版」または「3 連スレッド版」を投稿する。

### 投稿後に記録すべき URL・時刻チェック欄
- [ ] **GitHub Discussion（日本語）**: 投稿 URL ／ 投稿時刻（JST）を記録
- [ ] **GitHub Discussion（英語）**: 投稿 URL ／ 投稿時刻（JST）を記録
- [ ] **X（日本語）**: 投稿形式（単発 or 3 連スレッド） ／ 投稿 URL ／ 投稿時刻（JST）を記録
- [ ] **X（英語）**: 日本語投稿から 15〜30 分以上の間隔確認 ／ 投稿形式（単発 or 3 連スレッド） ／ 投稿 URL ／ 投稿時刻（JST）を記録
- [ ] **外部 PR フォローメモ**: WinGet（PR `#519647`）・awesome-postgres（PR `#741`）は提出済み・マージ待ちのまま維持されていることを確認

---

## 3. X 投稿文字数実測一覧（全 8 ポスト・上限 280 文字以内）

URL は X 仕様どおり 1 本あたり 23 文字換算、日本語・全角記号は 2 文字換算で自動計測済みです。

| ポスト種別 | 生文字数 | X 重み付き文字数 | 上限判定（<= 280） |
| --- | ---: | ---: | --- |
| X 日本語・単発版 | 209 | **263 / 280** | OK |
| X 日本語・スレッド 1/3 | 185 | **246 / 280** | OK |
| X 日本語・スレッド 2/3 | 229 | **276 / 280** | OK |
| X 日本語・スレッド 3/3 | 281 | **235 / 280** | OK |
| X 英語・単発版 | 286 | **271 / 280** | OK |
| X 英語・スレッド 1/3 | 284 | **269 / 280** | OK |
| X 英語・スレッド 2/3 | 280 | **261 / 280** | OK |
| X 英語・スレッド 3/3 | 322 | **232 / 280** | OK |

---

## 4. そのままコピーできる最終投稿テキスト（PR `#1731` 正本準拠）

### 4.1 GitHub Discussion（日本語版・投稿先: `Announcements` / `announcements`）

#### タイトル

```text
pgextwin 公開のお知らせ: Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ & CLI 1.0.0
```

#### 本文

```markdown
Windows x64 環境で PostgreSQL 15–19 の拡張機能を安全に探索・取得・検証・導入するための非公式プロジェクト **pgextwin** を公開しました。

### 主な内容

- **対応範囲**: Windows x64 向け PostgreSQL `15` / `16` / `17` / `18` / `19` に対し、収録 **63 拡張・296 枠** を公開しています（各拡張は上流プロジェクトのライセンスおよび第三者通知を保持しています）。
- **日本語カタログサイト完備**: [日本語カタログサイト](https://pgextwin.github.io/catalog/ja/) では、掲載 **70/70 件**（収録 63 拡張＋外部・スタンドアロン 7 パッケージ）の説明文と、[非収録 29 件](https://pgextwin.github.io/catalog/ja/not-included.html) の理由・最終確認日・公式リンクをすべて日本語で閲覧できます。
- **利用者向け・開発者向けの二分構成 README**: `pgextwin/catalog` および `pgextwin/build` の両 README は、「PostgreSQL 利用者向け」と「拡張機能開発者・上流メンテナ向け」の 2 部構成で公開しています。
- **単体 CLI 1.0.0（`pgextwin.exe`）**: 署名付きカタログデータ（`pgextwin.catalog.feed/v1`）を参照し、`list`・`download`・`verify`・`install` を 1 つの Windows x64 実行ファイルで提供します。
- **検証と安全境界**:
  - `pgextwin list`・`download`・`verify` および既定の `install`（事前確認のみのドライラン）は非侵襲で、PostgreSQL 本体・Windows サービス・Windows レジストリ・`postgresql.conf`・独自の環境変数を変更しません。
  - 明示指定の `pgextwin install --apply` は、PostgreSQL 停止状態で署名済みの導入許可データおよび来歴証明を検証したうえで、NTFS ジャーナルと `.pgextwin-install\OWNERS.json` 所有台帳を用いてファイルを配置します。`CREATE EXTENSION` の実行は引き続き管理者による明示的な SQL 手順です。

### 導入方法

#### 1. Scoop（公開済みバケット）

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
pgextwin --version
```

#### 2. GitHub Releases から直接ダウンロード

- リリースページ: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- `pgextwin.exe`（`10,091,520 bytes`、SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`）と `SHA256SUMS.txt` を確認のうえ `PATH` の通ったフォルダへ配置してください。

> **外部パッケージ・一覧への提出状況**: WinGet（[microsoft/winget-pkgs PR #519647](https://github.com/microsoft/winget-pkgs/pull/519647)）および awesome-postgres（[dhamaniasad/awesome-postgres PR #741](https://github.com/dhamaniasad/awesome-postgres/pull/741)）は**提出済み・マージ待ち**です（現時点では未マージのため、マージ完了後に別途ご案内します）。

### クイック例

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

`pgextwin install` の詳細な手順・前提条件は [インストールガイド](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/install.md) を参照してください。

### リンク

- **カタログサイト（日本語）**: https://pgextwin.github.io/catalog/ja/
- **非収録項目一覧（日本語・29 件）**: https://pgextwin.github.io/catalog/ja/not-included.html
- **ドキュメントハブ**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md
- **クイックスタート**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/quickstart.md
- **CLI 1.0 リファレンス**: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/cli-reference.md
- **カタログ & CLI リポジトリ**: https://github.com/pgextwin/catalog
- **ビルドレシピ & バイナリリポジトリ**: https://github.com/pgextwin/build
- **Scoop バケット（公開済み）**: https://github.com/pgextwin/scoop-pgextwin

本プロジェクトは独立した非公式の Windows パッケージング・カタログ提供プロジェクトです。不具合報告やご要望は `pgextwin` 側のリポジトリへお寄せください。
```

---

### 4.2 GitHub Discussion（英語版・投稿先: `Announcements` / `announcements`）

#### Title

```text
Introducing pgextwin: Unofficial Windows x64 Catalog & CLI 1.0.0 for PostgreSQL 15–19 Extensions
```

#### Body

```markdown
We are pleased to announce the public release of **pgextwin**, an independent, unofficial project providing Windows x64 PostgreSQL `15`–`19` extension builds, a signed catalog, and a standalone CLI (`pgextwin.exe`).

### Highlights

- **Coverage**: **63 included extensions (296 slots)** built and verified for Windows x64 across PostgreSQL `15`, `16`, `17`, `18`, and `19`, while preserving upstream licenses and third-party notices.
- **Full English & Japanese Catalog Site**: The [Japanese catalog site](https://pgextwin.github.io/catalog/ja/) now provides localized Japanese descriptions for all **70/70** listed packages (63 included extensions + 7 external/standalone packages) as well as all **29** non-included items, alongside the [English catalog site](https://pgextwin.github.io/catalog/en/).
- **Role-Split READMEs**: Both `pgextwin/catalog` and `pgextwin/build` READMEs are organized into two clear sections: **For PostgreSQL users** and **For extension developers and upstream maintainers**.
- **Standalone CLI 1.0.0 (`pgextwin.exe`)**: Reads the signed `pgextwin.catalog.feed/v1` catalog and supports `list`, `download`, `verify`, and `install` in a single Windows x64 executable.
- **Verification & Safety Boundaries**:
  - `pgextwin list`, `download`, `verify`, and default `install` (dry-run) are non-invasive and do not modify PostgreSQL installations, Windows services, the Windows Registry, `postgresql.conf`, or custom environment variables.
  - Opt-in `pgextwin install --apply` verifies the signed install grant and provenance proofs before placing files into the PostgreSQL prefix via an NTFS journal and `.pgextwin-install\OWNERS.json` ownership ledger while PostgreSQL is stopped. Running `CREATE EXTENSION` remains an explicit administrator SQL step.

### Getting Started

#### 1. Scoop (Public Bucket Published)

```powershell
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin
pgextwin --version
```

#### 2. Direct Download from GitHub Releases

- Release page: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
- Verify `pgextwin.exe` (`10,091,520 bytes`, SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`) against `SHA256SUMS.txt` and place it on your `PATH`.

> **External distribution status**: Pull requests to WinGet ([microsoft/winget-pkgs PR #519647](https://github.com/microsoft/winget-pkgs/pull/519647)) and awesome-postgres ([dhamaniasad/awesome-postgres PR #741](https://github.com/dhamaniasad/awesome-postgres/pull/741)) have been **submitted and are pending merge** (not yet merged).

### Quick Example

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

For full `pgextwin install` syntax and prerequisites, see the [Install Guide](https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md).

### Links

- **Catalog Website (English)**: https://pgextwin.github.io/catalog/en/
- **Catalog Website (Japanese)**: https://pgextwin.github.io/catalog/ja/
- **Documentation Hub**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md
- **Quickstart Guide**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/quickstart.md
- **CLI 1.0 Reference**: https://github.com/pgextwin/catalog/blob/main/site/en/docs/cli-reference.md
- **Catalog & CLI Repository**: https://github.com/pgextwin/catalog
- **Build Recipes & Binaries Repository**: https://github.com/pgextwin/build
- **Scoop Bucket (Published)**: https://github.com/pgextwin/scoop-pgextwin

`pgextwin` is an independent, unofficial Windows packaging and catalog effort. Please report Windows build or CLI issues on the `pgextwin` repositories rather than upstream extension trackers.
```

---

### 4.3 X 日本語（単発版 ＋ 3 連スレッド版）

#### 単発版（263 / 280）

```text
Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ＆CLI 1.0.0「pgextwin」を公開しました。
収録63拡張・296枠、日本語サイトは全70件＋非収録29件も日本語対応。Scoop公開済み（WinGet PR#519647・awesome-postgres PR#741は提出済み・マージ待ち）。
https://pgextwin.github.io/catalog/ja/
```

#### スレッド 1/3（246 / 280）

```text
Windows x64 向け PostgreSQL 15–19 の非公式拡張カタログ＆CLI 1.0.0「pgextwin」を公開しました。
収録63拡張・296枠を単体EXEで検索・取得・検証・install可能。日本語サイトは収録63＋外部7＝70件と非収録29件を日本語表示しています。
https://pgextwin.github.io/catalog/ja/
```

#### スレッド 2/3（276 / 280）

```text
Scoop バケット公開済みです：
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin

install は既定では事前確認のみ（書き込みなし）、PG 停止時の --apply で検証済み配置。サービスや postgresql.conf は変更せず、CREATE EXTENSION は管理者実行のままです。
```

#### スレッド 3/3（235 / 280）

```text
catalog / build 両 README は利用者向け・開発者向けの二分構成です（WinGet #519647・awesome-postgres #741 は提出済み・マージ待ち）：
CLI 1.0.0: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
ビルド: https://github.com/pgextwin/build
ドキュメント: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md
```

---

### 4.4 X 英語（単発版 ＋ 3 連スレッド版）

#### Single Post（271 / 280）

```text
pgextwin is public: unofficial Windows x64 catalog & CLI 1.0.0 for PostgreSQL 15–19.
63 included extensions (296 slots), EN/JA site (70/70 + 29 non-included localized), & Scoop bucket live. WinGet #519647 & awesome-postgres #741 PRs pending merge.
https://pgextwin.github.io/catalog/en/
```

#### Thread 1/3（269 / 280）

```text
Introducing pgextwin: unofficial Windows x64 catalog & CLI 1.0.0 (pgextwin.exe) for PostgreSQL 15–19 extensions.
63 included extensions (296 slots), offline verification, journaled NTFS install, & full EN/JA site (70 packages + 29 non-included).
https://pgextwin.github.io/catalog/en/
```

#### Thread 2/3（261 / 280）

```text
Install via our public Scoop bucket:
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin

`install` is dry-run by default; `--apply` uses an NTFS journal & OWNERS.json while PG is stopped. Services & postgresql.conf stay untouched.
```

#### Thread 3/3（232 / 280）

```text
Both catalog & build READMEs split PostgreSQL user and developer guides (WinGet #519647 & awesome-postgres #741 PRs are pending merge):
CLI 1.0.0: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
Builds: https://github.com/pgextwin/build
Docs: https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md
```
