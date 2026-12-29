# 正式生産ビルド（`pgextwin/build`）PostgreSQL 取得方式一本化 直接入力（ドラフト）

- **ステータス**: staging ドラフト直接入力（**`pgextwin/build`・`pgextwin/catalog` 無変更・未マージ・未 dispatch・公開/署名/上流送信なし**）
- **進捗管理**: 内部「正式生産 build 一本化 直接入力」**`0/1 → 1/1`**（親「PostgreSQL 取得方式」は正式適用まで不変。staging Run `52455052526` PASS で `3/5 → 4/5`、次バッチ公開後の正式生産適用完了で `4/5 → 5/5`）
- **正式生産リポジトリ基準**: `pgextwin/build` `main`（実測 HEAD `0ebbc9fe457fad6b37597a4c4fe38538906c2db8`）
- **差分パッチ入力**: [`PROD-BUILD-PATCH-BLUEPRINT.md`](./PROD-BUILD-PATCH-BLUEPRINT.md)（Chocolatey・陳腐化フォールバック表撤去、事前 SHA-256 ピン直取得、`check_postgresql_update.py` 再利用の具体パッチ）

## 1. 概要・方針（JA / EN）

### 日本語（JA）
- **概要**: 次バッチ公開後の正式生産ビルド（pgextwin/build）において、Chocolatey インストーラー依存を廃止し、事前 SHA-256 ピン付き EDB 公式 ZIP 直取得とビルド開始時の非ブロッキング CI 更新警告へ一本化するための適用計画です。
- **セキュリティ・更新検知方針**: 正式生産ビルドでは自動解決による未ピン取得は行わず、metadata/postgresql.json に事前固定した EDB ZIP URL と SHA-256 を厳密照合して展開します。更新検知はビルド開始時に ::warning とステップサマリーへ通知するのみで、ピンの自動書き換えやビルド停止は行いません。

### English (EN)
- **Title**: Formal Production Build (pgextwin/build) PostgreSQL Acquisition Unification Direct Input
- **Summary**: This direct input defines the post-batch migration plan for pgextwin/build to replace Chocolatey installers with pre-pinned EDB official ZIP direct downloads verified by SHA-256, paired with a non-blocking build-start CI update warning.
- **Security & Update Policy**: Formal production builds never auto-download unpinned archives; they strictly verify each pre-pinned EDB ZIP URL and SHA-256 from metadata/postgresql.json. Update detection emits only a GitHub Actions ::warning and step summary at build start without auto-updating pins or blocking builds.

## 2. staging `#1905`・`#1906` 統合結果と再利用方針

- **`#1905`** (`candidate/postgresql-update-ci-warning-v1` @ `01332c021f2d13310cda96aa32d45104995f415d`, OPEN Draft): resolve_postgresql.py の diff_report を再利用し、ビルド開始時に versions.json+versions.rss と metadata/postgresql.json を比較（new-minor-available のみ ::warning＋GITHUB_STEP_SUMMARY、revision 差はサマリー情報のみ、エラー時も exit 0）。
- **`#1906`** (`candidate/staging-wf-pg-auto-resolution-switch-v1` @ `86cb9eb84374ac1ce425bf1e7ead0f4d60fb2939`, OPEN Draft, Run `52455052526`): staging 対象 2 WF を versions.json＋EDB ZIP 自動解決へ切替済み。#1905 の scripts/check_postgresql_update.py へ一本化済み（旧 warn_postgresql_pin_diff.py は削除済み）、adapter 不在ガード＋PG18 クラスタースモーク付きで Run 52455052526 dispatch 済み。
- **重複解消状態**: #1906 HEAD 86cb9eb8 にて重複していた warn_postgresql_pin_diff.py を撤去し、#1905 の scripts/check_postgresql_update.py へ一本化済み（重複解消）。
- **正式生産への一本化方針**: 正式生産 pgextwin/build は自動解決ダウンロードを行わず『事前 SHA-256 ピン付き EDB ZIP 直取得』を採用し、CI 警告は staging #1905/#1906 で一本化・実証済みの scripts/check_postgresql_update.py と scripts/resolve_postgresql.py（read-only diff_report 専用）を重複実装せずそのまま移植・再利用する。

## 3. `pgextwin/build` 反映先ファイル・具体差分案

| 反映先ファイル（`pgextwin/build`） | 種別 | 具体差分案 |
|---|---|---|
| `metadata/postgresql.json` | `modify` | PG 15–19 の各エントリへ事前検証済み EDB ZIP ピン（edbZipVersion, edbZipUrl, edbZipSha256［64桁小文字hex］）を追加。minor / eol / testPort (15432) は維持し、切替完了後に chocolateyPackage / chocolateyVersion を撤去。実 SHA-256 値は適用直前に resolve_postgresql.py resolve --supported で取得する（捏造禁止・未確認）。 |
| `scripts/resolve-matrix.ps1` | `modify` | metadata/postgresql.json から edbZipVersion / edbZipUrl / edbZipSha256 を matrix JSON 行へ引き渡し、URL プレフィックス（https://get.enterprisedb.com/postgresql/）と 64桁小文字 hex SHA-256 形式を検証。chocolateyPackage / chocolateyVersion 出力を置換。 |
| `scripts/install-postgresql.ps1` | `modify` | Chocolatey .exe 実行とハードコードフォールバック表を撤去し、事前ピン済み edbZipUrl からの直取得＋Get-FileHash -Algorithm SHA256 厳密照合（不一致時はファイル削除し即エラー）＋Expand-Archive 展開＋postgres.h / postgres.lib / 必須バイナリ / postgres.exe -V / pg_config.exe --version 検証＋PGROOT / PGPORT / PATH 出力へ一本化。 |
| `scripts/resolve_postgresql.py` | `add` | staging main（3fb414f2）から移植（diff_report の読み取り専用照合専用として使用。正式生産ビルドでは自動解決ダウンロードを呼び出さない）。 |
| `scripts/check_postgresql_update.py` | `add` | staging #1905（01332c02）から移植。ビルド開始時に versions.json＋versions.rss と metadata/postgresql.json を照合し、new-minor-available のみ ::warning＋GITHUB_STEP_SUMMARY 出力（自動更新なし・エラー時も exit 0 で非ブロッキング）。 |
| `.github/workflows/build-extension.yml` | `modify` | (1) ビルド開始時（plan ジョブ）に python scripts/check_postgresql_update.py --metadata metadata/postgresql.json を非ブロッキング追加、(2) L151–154 の install-postgresql.ps1 呼び出しを -Major / -EdbZipUrl / -EdbZipSha256 / -TestPort 引数へ切替（-ChocolateyPackage / -ChocolateyVersion 撤去）、(3) L163 / L175 の --prior $env:PGROOT 契約は不変維持。 |
| `.github/workflows/validate.yml` | `modify` | metadata/postgresql.json の edbZipUrl / edbZipSha256 形式検証および tests/test_resolve_postgresql.py・tests/test_check_postgresql_update.py 実行ステップを追加。 |
| `tests/test_resolve_postgresql.py & tests/test_check_postgresql_update.py` | `add` | staging main / #1905 の単体テスト一式を移植し、正式生産リポジトリ側でもモック検証を常時 PASS させる。 |

## 4. 適用手順（次バッチ公開後・オーナー承認後に実施）

- 1. 次バッチ公開完了および staging #1905/#1906 統合・Muse dispatch 検証（親 4/5）完了後に着手する。
- 2. staging の resolve_postgresql.py resolve --supported を実行し、PG 15–19 の最新 EDB ZIP URL・バージョン・.sha256 サイドカー検証済み 64桁 SHA-256 を採取する。
- 3. pgextwin/build の新規ブランチ上で metadata/postgresql.json・scripts/resolve-matrix.ps1・scripts/install-postgresql.ps1・scripts/resolve_postgresql.py・scripts/check_postgresql_update.py・.github/workflows/build-extension.yml・.github/workflows/validate.yml・tests/ を更新する。
- 4. ローカルおよび validate.yml で静的テスト・モックテスト・metadata スキーマ検証を全件 PASS させる。
- 5. オーナー承認後、非公開またはテスト対象拡張 1 件で build-extension.yml を PG 15–19 実行し、(a) SHA-256 検証済み EDB ZIP 展開＋PGROOT 契約、(b) --prior $env:PGROOT 正常動作、(c) ビルド開始時 CI 警告の非ブロッキング動作を確認する。
- 6. 全検証通過・オーナー最終承認後に pgextwin/build main へマージし、親「PostgreSQL 取得方式」を 5/5 へ完了する。

## 5. 検証手順

1. 静的検証: metadata/postgresql.json 全 5 メジャー（PG 15–19）の edbZipUrl（HTTPS EDB 公式 URL）および edbZipSha256（64桁小文字 hex）形式検証
2. フェイルクローズ検証: install-postgresql.ps1 に意図的 SHA-256 不一致を与えた場合に ZIP を削除し非 0 終了することを確認
3. 非ブロッキング警告検証: check_postgresql_update.py が new-minor-available で ::warning＋GITHUB_STEP_SUMMARY を出しつつ exit 0、ネットワーク失敗時も exit 0 を返すことを確認
4. エンドツーエンド検証: build-extension.yml で PG 15–19 全スロットのビルド・機能スモーク・SBOM 生成・--prior $env:PGROOT が PASS することを確認

## 6. 未確認項目（捏造禁止・適用時実測）

1. 未確認: 適用時点での PG 15–19 各 EDB ZIP の最新バージョン文字列・URL・64桁 SHA-256 値（次バッチ公開後の適用直前に resolve_postgresql.py resolve --supported で実測取得する）
2. 未確認: pgextwin/build 側の --prior $env:PGROOT 処理および既存拡張ビルドスクリプトにおけるポータブル EDB ZIP 展開パスでの PG 15–19 実測結果（次バッチ公開後の初回検証で実測）
3. 未確認: staging #1906 Run 52455052526（HEAD 86cb9eb84374ac1ce425bf1e7ead0f4d60fb2939）の最終完了結果（PASS 確認で親 3/5→4/5）
