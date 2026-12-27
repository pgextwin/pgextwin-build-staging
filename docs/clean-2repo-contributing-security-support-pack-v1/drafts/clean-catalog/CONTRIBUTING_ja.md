# pgextwin カタログへの貢献ガイド

[English](CONTRIBUTING.md)

`pgextwin/catalog` への関心をお寄せいただきありがとうございます。pgextwin は、1つの CLI（`list` / `download` / `verify` / `install`）と署名付きカタログにより、Windows x64 向け PostgreSQL 15〜19 拡張機能を安全に検索・検証・導入できる環境を目指しています。

## すべての貢献における必須要件

1. **ライセンスと来歴の整合性（必須）**
   - pgextwin 独自の CLI コード・カタログツール・文書には [PostgreSQL License](LICENSE) を適用します。
   - `pgextwin/build` による中央ビルドと外部提供元のオリジナル配布物の区別を維持し、上流ライセンス表示や非収録理由を省略・改変しないでください。
2. **CLI 契約と日英整合性の維持**
   - `tools/registry-v1/README.md` に定める CLI 契約（コマンド挙動・JSON 出力形式・終了コード）を維持してください。
   - 英語・日本語の公開文書（`README.md` / `README_ja.md`、`site/en/` / `site/ja/`）は事実に基づき整合させ、未確認の URL・SHA-256・版番号を捏造しないでください。
3. **上流との差分の明示**
   - 上流の配布形態や導入前提と異なる点がある場合は、文書およびプルリクエスト本文に明確に記載してください。

## プルリクエストの流れ

1. CLI の機能追加、カタログスキーマ変更、非収録項目の状況更新を行う前に、`{{CATALOG_ISSUES_URL}}` または `{{DISCUSSIONS_URL}}` で共有してください。
2. プルリクエスト作成前にローカルの単体試験・検証を実行してください。
3. セキュリティ脆弱性は公開 Issue やプルリクエストに投稿せず、[SECURITY_ja.md](SECURITY_ja.md) の非公開経路をご利用ください。
