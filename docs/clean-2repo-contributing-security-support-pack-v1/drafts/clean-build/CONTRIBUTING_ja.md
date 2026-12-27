# pgextwin build への貢献ガイド

[English](CONTRIBUTING.md)

`pgextwin/build` への関心をお寄せいただきありがとうございます。pgextwin は、1つの CLI と署名付きカタログを通じて、対応する PostgreSQL 15〜19 向け Windows x64 拡張機能を安全に揃えることを目的としています。

## すべての貢献における必須要件

1. **ライセンスおよび第三者通知の確認（必須）**
   - pgextwin 独自のビルド用ツールおよび文書には [PostgreSQL License](LICENSE) を適用します。
   - 第三者の拡張機能・同梱ライブラリ・上流由来パッチを追加・更新する場合は、`extensions/<name>/licenses/` に検証済みライセンスファイルを配置し、必要な表示を `THIRD-PARTY-NOTICES.md` に反映してください。
   - ライセンス条件や同梱依存物の通知を確認できないパッケージは収録できません。
2. **上流ピンの明示と差分の透明化**
   - `extensions/<name>/extension.json` に対象となる上流タグまたはコミット SHA を明示してください。
   - Windows x64 / MSVC 互換パッチは最小限にとどめ、`extensions/<name>/patches/` 配下に分離したうえで、変更理由と上流との差分を明記してください。
3. **再現可能な Windows x64 ビルドとスモークテスト**
   - 対象 PostgreSQL メジャーバージョン（15〜19）に対する `extensions/<name>/tests/smoke-test.ps1` および `test-contract.json` を整備してください。
   - 未固定の外部取得やローカル固有パスの混入がないことを確認してください。

## プルリクエストの流れ

1. 新規拡張の追加やパッケージ規約の変更を行う前に、`{{BUILD_ISSUES_URL}}` で方針を相談してください。
2. プルリクエストには、対象拡張・対応 PostgreSQL バージョン・ライセンス確認状況・上流差分の概要を明記してください。
3. セキュリティ脆弱性は公開 Issue やプルリクエストに投稿せず、[SECURITY_ja.md](SECURITY_ja.md) の非公開経路をご利用ください。
