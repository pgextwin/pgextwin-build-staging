# 公開ドキュメント68文書 クロスリポ相対リンク調整 直接入力束（v1）

- **生成時刻**: `2026-12-27T22:38:17+09:00`
- **基準**: `#1455`（HEAD `0999480a`）・`#1456`（HEAD `890f881e`）・全68文書／84書込配置
- **件数照合の明記（28/28実測全件解消）**: `#1455` 機械監査JSON実測および `#1456`（不足4文書・破損リンク0件）の再照合の結果、全68文書・84配置における要調整リンクの実測全件は **28箇所**（`catalog-clean-candidate` 側 `shared-2repo` 8配置）です。前回チャット報告の「30箇所」表記は既存リポ実体で正常解決するリンク（`validLiveRepoRelativeLinksCount=26`）との差分の2件誤記であり、水増しせず実測全件 **28/28箇所** として解消しました。
- **現状維持**: `ready実測 14/68`・`ready見込み 20/68`・`clean本適用 0/68`（実適用・前倒し切替なし）。

## 1. 調整内訳サマリ

| 区分 | 件数 | 内容 |
| --- | ---: | --- |
| 絶対URL化（`https://github.com/pgextwin/build/blob/main/...`） | **28** | `catalog-clean-candidate` へ配置される `shared-2repo` 8ファイル内の `build` 専用ファイル参照 |
| 相対パス修正 | **0** | 同一リポ内でパス誤りのリンクはなし |
| `null` 待ちリンク | **0** | 参照先8パスはすべて `pgextwin/build` の確定配置先（84配置内） |
| 調整不要（`build` 側・既存リポ実体・`#1456`） | — | `build-clean-candidate` 24配置は破損0件、既存リポ実体リンク26件、`#1456` 4文書は破損0件 |
| **適用後残存リンク切れ** | **0** | 全68文書・全84書込配置で相対リンク切れゼロ |

## 2. 全28箇所 調整一覧

| ID | 配置先・行 | 現行リンク | 調整後リンク（catalog配置版） | 根拠 |
| --- | --- | --- | --- | --- |
| XRL-01 | `pgextwin/catalog-clean-candidate:CHANGELOG.md` L26 | `docs/releases/release-notes-en.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-en.md` | `pgextwin/build` 専用配置 |
| XRL-02 | `pgextwin/catalog-clean-candidate:CHANGELOG.md` L26 | `CONTRIBUTING.md` | `https://github.com/pgextwin/build/blob/main/CONTRIBUTING.md` | `pgextwin/build` 専用配置 |
| XRL-03 | `pgextwin/catalog-clean-candidate:CHANGELOG.md` L26 | `SECURITY.md` | `https://github.com/pgextwin/build/blob/main/SECURITY.md` | `pgextwin/build` 専用配置 |
| XRL-04 | `pgextwin/catalog-clean-candidate:CHANGELOG.md` L26 | `SUPPORT.md` | `https://github.com/pgextwin/build/blob/main/SUPPORT.md` | `pgextwin/build` 専用配置 |
| XRL-05 | `pgextwin/catalog-clean-candidate:CHANGELOG_ja.md` L26 | `docs/releases/release-notes-ja.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-ja.md` | `pgextwin/build` 専用配置 |
| XRL-06 | `pgextwin/catalog-clean-candidate:CHANGELOG_ja.md` L26 | `CONTRIBUTING_ja.md` | `https://github.com/pgextwin/build/blob/main/CONTRIBUTING_ja.md` | `pgextwin/build` 専用配置 |
| XRL-07 | `pgextwin/catalog-clean-candidate:CHANGELOG_ja.md` L26 | `SECURITY_ja.md` | `https://github.com/pgextwin/build/blob/main/SECURITY_ja.md` | `pgextwin/build` 専用配置 |
| XRL-08 | `pgextwin/catalog-clean-candidate:CHANGELOG_ja.md` L26 | `SUPPORT_ja.md` | `https://github.com/pgextwin/build/blob/main/SUPPORT_ja.md` | `pgextwin/build` 専用配置 |
| XRL-09 | `pgextwin/catalog-clean-candidate:CODE_OF_CONDUCT.md` L23 | `SECURITY.md` | `https://github.com/pgextwin/build/blob/main/SECURITY.md` | `pgextwin/build` 専用配置 |
| XRL-10 | `pgextwin/catalog-clean-candidate:CODE_OF_CONDUCT_ja.md` L23 | `SECURITY_ja.md` | `https://github.com/pgextwin/build/blob/main/SECURITY_ja.md` | `pgextwin/build` 専用配置 |
| XRL-11 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION.md` L16 | `releases/release-notes-en.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-en.md` | `pgextwin/build` 専用配置 |
| XRL-12 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION.md` L21 | `../SECURITY.md` | `https://github.com/pgextwin/build/blob/main/SECURITY.md` | `pgextwin/build` 専用配置 |
| XRL-13 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION.md` L26 | `releases/release-notes-en.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-en.md` | `pgextwin/build` 専用配置 |
| XRL-14 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION.md` L26 | `../SECURITY.md` | `https://github.com/pgextwin/build/blob/main/SECURITY.md` | `pgextwin/build` 専用配置 |
| XRL-15 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION.md` L26 | `../SUPPORT.md` | `https://github.com/pgextwin/build/blob/main/SUPPORT.md` | `pgextwin/build` 専用配置 |
| XRL-16 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION_ja.md` L16 | `releases/release-notes-ja.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-ja.md` | `pgextwin/build` 専用配置 |
| XRL-17 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION_ja.md` L21 | `../SECURITY_ja.md` | `https://github.com/pgextwin/build/blob/main/SECURITY_ja.md` | `pgextwin/build` 専用配置 |
| XRL-18 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION_ja.md` L26 | `releases/release-notes-ja.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-ja.md` | `pgextwin/build` 専用配置 |
| XRL-19 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION_ja.md` L26 | `../SECURITY_ja.md` | `https://github.com/pgextwin/build/blob/main/SECURITY_ja.md` | `pgextwin/build` 専用配置 |
| XRL-20 | `pgextwin/catalog-clean-candidate:docs/DEPRECATION_ja.md` L26 | `../SUPPORT_ja.md` | `https://github.com/pgextwin/build/blob/main/SUPPORT_ja.md` | `pgextwin/build` 専用配置 |
| XRL-21 | `pgextwin/catalog-clean-candidate:docs/VERSIONING.md` L25 | `releases/release-notes-en.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-en.md` | `pgextwin/build` 専用配置 |
| XRL-22 | `pgextwin/catalog-clean-candidate:docs/VERSIONING.md` L25 | `../CONTRIBUTING.md` | `https://github.com/pgextwin/build/blob/main/CONTRIBUTING.md` | `pgextwin/build` 専用配置 |
| XRL-23 | `pgextwin/catalog-clean-candidate:docs/VERSIONING.md` L25 | `../SECURITY.md` | `https://github.com/pgextwin/build/blob/main/SECURITY.md` | `pgextwin/build` 専用配置 |
| XRL-24 | `pgextwin/catalog-clean-candidate:docs/VERSIONING.md` L25 | `../SUPPORT.md` | `https://github.com/pgextwin/build/blob/main/SUPPORT.md` | `pgextwin/build` 専用配置 |
| XRL-25 | `pgextwin/catalog-clean-candidate:docs/VERSIONING_ja.md` L25 | `releases/release-notes-ja.md` | `https://github.com/pgextwin/build/blob/main/docs/releases/release-notes-ja.md` | `pgextwin/build` 専用配置 |
| XRL-26 | `pgextwin/catalog-clean-candidate:docs/VERSIONING_ja.md` L25 | `../CONTRIBUTING_ja.md` | `https://github.com/pgextwin/build/blob/main/CONTRIBUTING_ja.md` | `pgextwin/build` 専用配置 |
| XRL-27 | `pgextwin/catalog-clean-candidate:docs/VERSIONING_ja.md` L25 | `../SECURITY_ja.md` | `https://github.com/pgextwin/build/blob/main/SECURITY_ja.md` | `pgextwin/build` 専用配置 |
| XRL-28 | `pgextwin/catalog-clean-candidate:docs/VERSIONING_ja.md` L25 | `../SUPPORT_ja.md` | `https://github.com/pgextwin/build/blob/main/SUPPORT_ja.md` | `pgextwin/build` 専用配置 |
