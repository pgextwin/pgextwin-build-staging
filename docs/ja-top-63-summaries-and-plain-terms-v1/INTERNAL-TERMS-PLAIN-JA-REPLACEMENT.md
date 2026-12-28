# 内部用語の平易化一覧と `build_site.py` 組み込みガイド

- 照合対象リポジトリ: `pgextwin/catalog` (`main` @ `cb0f275a6e00d9f1474246989ea94dcfd1ee63b4`)
- 対象ファイル: `tools/site/build_site.py`（`COPY["ja"]`・検索フィルタUI）、`site/ja/index.html`、`README_ja.md`
- 目的: 利用者視点で意味が伝わりにくい内部用語（「中央ビルド」「セントラルカタログ」「296 枠」「出所情報」など）を、**一般利用者向け表示では平易な日本語**へ統一し、**開発者向け・技術仕様セクションでは初出時に平易な補足**を添える。

---

## 1. 内部用語 → 利用者向け平易表現の対照表

| # | 現在の内部用語・表現 | 主な出現箇所（`cb0f275a` 実測） | 利用者向け（トップページ・CLI導入ガイド）の推奨置換 | 開発者向け・技術仕様での扱い |
|---|---|---|---|---|
| 1 | 中央ビルド収録拡張 / 中央収録 | `build_site.py` L49, L57 / `README_ja.md` L28, L42 | **pgextwin 収録の拡張機能** / **pgextwin 提供パッケージ** | CLI 引数 `--origin central` をそのまま残し、初出で「pgextwin 側が検証・配布する収録パッケージ（CLI では `--origin central`）」と補足 |
| 2 | セントラルカタログ / 中央カタログ | `build_site.py` L51, L52, L60 / `README_ja.md` L5, L87 | **pgextwin カタログ** / **収録カタログ** | 技術仕様では「pgextwin 公式カタログ（`origin=central`）」と明記 |
| 3 | 署名付きカタログフィード / 署名済みカタログフィード | `build_site.py` L52, L57 / `README_ja.md` L62, L64 | **改ざん検証付きの拡張機能一覧** / **署名付きカタログデータ** | 初出で「署名付きカタログフィード（CLI が自動検証して読み込む JSON 形式の配信一覧）」と補足 |
| 4 | 296 枠（拡張機能 × PG メジャーバージョン） | `build_site.py` L49, L51, L52, L57 / `README_ja.md` L5, L42 | **63 拡張機能（PostgreSQL 15〜19 向けに計 296 パッケージ）** | 集計定義が必要な箇所のみ「計 296 組み合わせ（拡張機能 × 対応 PostgreSQL メジャーバージョン）」と併記 |
| 5 | 出所情報 / 来歴証明（provenance attestation） | `build_site.py` L51, L52, L57 / `README_ja.md` L71 | **配布元・ビルド元の検証情報** | 開発者向けでは「来歴証明（どのソースコード・ワークフローからビルドされたかの検証情報 / SLSA・Sigstore）」と初出補足 |
| 6 | 外部・スタンドアロンパッケージ / 上流・コミュニティビルド | `build_site.py` L49, L58 | **外部配布パッケージ・関連ツール** / **開発元やコミュニティが直接配布しているパッケージと関連ツール** | CLI 引数 `--origin external` をそのまま残し、「外部配布（`--origin external`）」と補足 |
| 7 | `<option value="central">central</option>` / `<option value="external">external</option>` | `build_site.py` L209（絞り込みドロップダウン） | 表示ラベルのみ日本語化: **`pgextwin 収録（central）`** / **`外部配布（external）`**（`value` 属性は `filter.js` 互換のため変更しない） | `value="central"` / `value="external"` と `data-origin` はそのまま維持 |
| 8 | 既定でドライランのインストール / 既定ドライラン | `build_site.py` L54, L56 | **既定では事前確認のみ（書き込みなし）** / **まずは書き込みせずに内容を確認し、`--apply` を付けたときだけ実際に反映** | 技術文書では「既定でドライラン（事前確認のみ、`--apply` 指定時のみ書き込み）」と併記 |
| 9 | インストール許可（grant） / 署名済みインストール許可情報 | `README_ja.md` L62, L71 | **署名済みの導入許可データ** | 初出で「インストール許可情報（grant：pgextwin が安全性と整合性を確認して署名した導入許可データ）」と補足 |

---

## 2. `tools/site/build_site.py` `COPY["ja"]` の具体的な差し替え案

`pgextwin/catalog` 本番適用時に `tools/site/build_site.py` の `COPY["ja"]`（L47–67）および L209 のプルダウン表示を以下に差し替えることで、トップページ全体の用語を平易化できます（英語 `COPY["en"]`・URL・CLI コマンド・非収録 29 件データには影響しません）。

```python
 "ja": dict(
  title="pgextwin — Windows x64 向け PostgreSQL 拡張機能をひとつの CLI で",
  desc="Windows x64 向け PostgreSQL 15〜19 の拡張機能を、ひとつの CLI で検索・ダウンロード・検証・インストール。pgextwin 収録の 63 拡張機能（計 296 パッケージ）と外部配布パッケージを掲載。",
  headline="Windows x64 向け PostgreSQL 拡張機能をひとつの CLI で",
  lead="pgextwin は、Windows x64 版 PostgreSQL 15〜19 向けの拡張機能を検索・ダウンロード・検証・インストールできる単一の Windows CLI です。63 拡張機能（計 296 パッケージ）を、配布元・ビルド元の検証情報とライセンス表記付きで提供しています。",
  features=[("検証済みの収録カタログ","63 拡張機能（PostgreSQL 15〜19 向けに計 296 パッケージ）を、配布元・ビルド元の検証情報とライセンス表記付きの署名付きカタログデータで提供します。"),
            ("単一の Windows CLI","pgextwin.exe の list・download・verify・install の 4 コマンドで、Windows x64・PostgreSQL 15〜19 向けの拡張機能を扱えます。"),
            ("既定では事前確認のみ（書き込みなし）","install は既定で事前確認のみ（ドライラン）を実行し、--apply を指定した場合だけ実際にファイルを書き込みます。")],
  quick="クイックスタート", dl="pgextwin.exe をダウンロード", sha="SHA-256",
  steps=["pgextwin.exe をダウンロードし、SHA-256（下記）を確認します。","list で利用可能な拡張機能を検索します。","download と verify でパッケージを取得・検証します。","まずは install で書き込みせずに事前確認し、問題なければ install --apply で反映します。"],
  central="pgextwin 収録の拡張機能（63 件）", central_intro="Windows x64（PostgreSQL 15〜19）向けに 63 拡張機能（計 296 パッケージ）を収録し、配布元・ビルド元の検証情報とライセンス表記を公開しています。各項目を開くとバージョン・PostgreSQL 別ダウンロード・SHA-256 チェックサムを確認できます（CLI では --origin central）。",
  external="外部配布パッケージ・関連ツール", external_intro="開発元やコミュニティが直接配布しているパッケージや関連ツールも、同じカタログに掲載しています（CLI では --origin external）。",
  search="拡張機能を検索…", all_origins="すべての提供元", all_pg="すべての PostgreSQL メジャー",
  origin_central_label="pgextwin 収録（central）", origin_external_label="外部配布（external）",
  noninc="非収録項目", noninc_intro="pgextwin カタログに収録していない検討済み 29 項目について、理由・最終確認日・公式リンクを公開しています。",
  watch="公式ビルド監視中",
  docs="ドキュメントハブ", cli="CLI", home="カタログ", other="English",
  version="バージョン", license="ライセンス", pg="PostgreSQL", downloads="ダウンロード", last="最終確認日", official="公式サイト",
  users="PostgreSQL 利用者向け", users_d="CLI の入手、拡張機能のインストール、カタログ閲覧、困ったときの窓口はこちら。",
  devs="拡張機能開発者向け", devs_d="ビルドレシピ、署名・来歴証明、カタログフィード仕様、互換性メモ、連絡方法はこちら。",
  footer="ドキュメントハブ · GitHub（catalog / build リポジトリ） · サポート（GitHub Discussions） · セキュリティ報告（Private Vulnerability Reporting）",
 ),
```

### 絞り込みプルダウン（`build_site.py` L209）の変更点

`COPY["en"]` にも `origin_central_label="central", origin_external_label="external"` を追加し、L209 を以下に変更します。

```python
<select id="pkg-origin" aria-label="{c['all_origins']}"><option value="">{c['all_origins']}</option><option value="central">{c['origin_central_label']}</option><option value="external">{c['origin_external_label']}</option></select>
```

---

## 3. 63 拡張の日本語説明（`central-summaries-ja.json`）を `build_site.py` へ組み込む手順

### 現状の原因（実測）
- `registry/current.json` は `tools/registry-v1/schema/registry-v1.schema.json` により `packages[].summary` が `type: "string"`（かつ `additionalProperties: false`）に固定されている。
- `tools/site/build_site.py` L163–164 は `if isinstance(summary, dict): summary = summary.get(lang, "")` を持つものの、`registry/current.json` 側が英語の単純文字列（`ip4r` のみ英日併記）であるため、`site/ja/index.html` の 63 拡張の説明が英語のまま出力されていた。
- 一方、非収録 29 項目は `site/data/not-included.json` に `{"items": [{"id": ..., "displayName": {"ja": ..., "en": ...}, "reason": {"ja": ..., "en": ...}}]}` 形式で保持されているため日本語表示になっていた。

### 推奨の適用方法（`registry/current.json`・署名付きフィード無変更）
1. 本入力の `central-summaries-ja.json` を `pgextwin/catalog` の `site/data/central-summaries-ja.json` へ配置する。
2. `tools/site/build_site.py` の `build()` で `site/data/central-summaries-ja.json` を読み込み、`{item["id"]: item["summary"]["ja"] for item in data["items"]}` の辞書 `ja_summaries` を構築する。
3. `pkg_block(lang, p, origin, ja_summaries)` で、`lang == "ja"` かつ `p["name"] in ja_summaries` の場合に `summary = ja_summaries[p["name"]]` を採用する（`data-search` には日本語説明＋英語名・表示名を含めると日本語・英語どちらのキーワードでも検索可能になる）。
4. `site/data/not-included.json`（29 件）は一切変更しない。
5. `registry/current.json` および署名付きフィード（`feed/v1/current.json`）は一切変更しないため、既存スキーマ検証・署名整合性を壊さない。
6. 補足: `external` 枠の 7 パッケージ（`oracle_fdw`, `pg_crash`, `pg_jis`, `pg_trickle`, `pgbouncer`, `postgis`, `psqlodbc`）は今回の 63 拡張スコープ外だが、同じサイドカー方式で後から無理なく拡張できる。
