# リリースチェックリスト（Release Checklist）

`pgextwin` が更新パッケージや CLI リリース（`{{CLI_RELEASE_VERSION}}`）を公開する前に確認する検証項目の公開概要です。

## 1. バイナリ・枠の整合性確認

- [ ] 対象 Windows バイナリが宣言された PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64` / `x86`）と一致していること。
- [ ] カタログメタデータの配布元（`central` / `external` / `standalone`）およびカテゴリ（`extensions` / `spatial` / `tools` / `drivers`）が整合していること。

## 2. ライセンス・帰属表示の確認

- [ ] 拡張機能ごと・バージョンごとに一次の上流ライセンスおよび帰属表示を確認済みであること（不明・矛盾がある項目は収録せず HOLD とする。ライセンスガイド: `{{LICENSING_GUIDE_URL}}`）。

## 3. 署名付きフィードとクライアント検証

- [ ] `pgextwin list` に公開対象カタログが正しく反映されていること。
- [ ] 新規 ASCII フォルダ（`--output DIR`）への `pgextwin download` で元バイト列が再検証され、全量成功時に受領記録と署名付きフィード証明が保存されること。
- [ ] `pgextwin verify DIR [--json]` がアーキテクチャフィルタなしでフォルダ全体の検証に成功すること。

## 4. ドキュメント・リリースノートの日英整合

- [ ] 英語・日本語の Release Notes（`{{RELEASE_NOTES_URL}}`）および Changelog（`{{CHANGELOG_URL}}`）が同時に更新されていること（公開プロセス: `{{WEBSITE_PUBLISHING_JA_URL}}`）。
