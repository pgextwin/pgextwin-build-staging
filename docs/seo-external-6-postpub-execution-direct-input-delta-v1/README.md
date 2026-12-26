# SEO外部施策 6チャネル 公開後即実行 直接入力パック（差分補完 `0/6 → 6/6`, `+6`）

## 分子の変化
- **SEO外部施策 公開後即実行・検証・受領証跡 direct-input pack**: **`0/6 → 6/6`（+6）**
- **外部提出・公開・アカウント操作（維持）**: **`0/6`**（外部提出・公開・マージ・署名・送信・正式収録・dispatch・上流送信・`#930` 再開は一切行わない）

## 既存PRとの重複箇所と本PRの差分範囲（明記）
| 既存PR | 役割 | 本PRとの重複関係・差分 |
|---|---|---|
| `#830`（HEAD `f866458770`） | 旧リポジトリ・旧CLI前提の初期6チャネル準備＋manifest生成スクリプト | 生成スクリプトは再掲せず、クリーンリポジトリ＋CLI 1.0 体制へ統一 |
| `#1093`（HEAD `f01e0a9bb6`） | 新設リポジトリ・CLI 1.0 向けの10バインディング定義と `inputs.json` / `test_inputs.py` | `#1093` の10バインディング名（`BUILD_ID`〜`GA_ID`）とmanifest構造をそのまま参照・整合しつつ、`#1093` に含まれない **6チャネル別の完成済みPR提出文案・ローカル/HTTP/DevTools検証コマンド一式・保留/ロールバック条件・非公開受領証跡レコード雛形** を差分補完 |

## 対象6チャネル一覧
1. **Google Search Console**（URL-prefix `{SITE}`, HTML確認ファイル, `{SITE}sitemap.xml`）
2. **Bing Webmaster Tools**（Search Console インポートで `{SITE}` のみ選択）
3. **WinGet**（`microsoft/winget-pkgs`, `manifests/p/pgextwin/pgextwin/{VERSION}/`, ManifestVersion `1.6.0`）
4. **Scoop**（`ScoopInstaller/Main`, `bucket/pgextwin.json`, 普及基準未達時は保留）
5. **awesome-postgres**（`dhamaniasad/awesome-postgres`, `README.md` / `### CLI` の `pgcli`–`pgfence` 間）
6. **Analytics**（GA4 同意ゲート付き本番ウェブストリーム `{GA_ID}`, 非同意/staging通信ゼロ）

## 収録ファイル（4ファイル）
1. `README.md`: 重複/差分明記・6チャネル構成・検証方法
2. `seo-external-6-execution-direct-input.json`: 6チャネル統合機械可読直接入力＋受領証跡レコード雛形（SHA-256: `d76065670175088dab108f83e650fcde8cab917aed75420e3e1e1032787d6cf8`）
3. `seo-external-6-submission-drafts-and-verification.md`: 6チャネル提出文案・検証コマンド集・GA4同意ゲートスニペット雛形
4. `test_seo_external_6_execution_direct_input.py`: オフライン検証テスト（3件）

## オフライン検証テスト
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/seo-external-6-postpub-execution-direct-input-delta-v1/test_seo_external_6_execution_direct_input.py
```
