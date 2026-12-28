# 公開直後 外部検証（未ログイン確認文面 EN/JA）最終清書パック

- **振替理由（重複回避）**: SEO 提出前入力パック第 2 弾（Search Console・Bing・GA4）は既存ドラフト PR `#1665`（HEAD `83e1274fb181641bfe9cadbd9feac44283d796e1`、第 1 弾 `#1663` と合わせて SEO 提出文面 ready `6/6件` 完了済み）と重複するため、Muse 指示の振替先である **公開直後外部検証で使う未ログイン確認文面（site/README・Release/feed・Windows 新規 install 案内 EN/JA 計 6 文書）** の最終清書を実施しました。
- **整合正本**: 外部検証オーナー承認提示パック（PR `#1629`・`#1642`）の 3 段階・15 項目（`S1-1`〜`S3-5`）および検証済み CLI 1.0 非侵襲契約（`list` / `download --output DIR` / `verify`）に完全整合。
- **未発行値の非捏造**: `{{GA_ID}}`・`{{CLI_EXE_URL}}`・`{{CLI_SHA256}}`・`{{SIGNED_FEED_URL}}`・`{{PUBLIC_SITE_URL}}`・`{{RELEASE_DATE}}`・`{{RELEASE_TAG}}` 等の未確定値はすべて明示プレースホルダのまま保持しています。
- **状態維持**: 実 SEO 外部施策 `0/6件`・実外部検証 `0/1件`（正式収録・公開・署名・マージ・上流送信・外部登録なし）。

## 収録ファイル（計 9 ファイル）

- `STAGE1-SITE-README-VERIFY-EN.md` / `STAGE1-SITE-README-VERIFY-JA.md`（未ログイン site/README 確認 `S1-1`〜`S1-5`）
- `STAGE2-RELEASE-FEED-VERIFY-EN.md` / `STAGE2-RELEASE-FEED-VERIFY-JA.md`（Release・署名 feed 確認 `S2-1`〜`S2-5`）
- `STAGE3-WINDOWS-FRESH-INSTALL-GUIDE-EN.md` / `STAGE3-WINDOWS-FRESH-INSTALL-GUIDE-JA.md`（Windows x64 新規 install・動作確認 `S3-1`〜`S3-5`）
- `anonymous-verification-copy-manifest.json` / `test_post_launch_anonymous_verification_copy.py` / `README.md`
