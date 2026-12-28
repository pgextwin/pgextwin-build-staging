# 公開告知 最終投稿パック（告知投稿即実行入力 1/1）

オーナー承認後に即投稿できるよう、`pgextwin/catalog` の GitHub Discussions カテゴリ実地確認結果と、PR `#1731` 正本に基づくコピー即投稿用テキスト（Discussion 日英・X 日本語 4 ポスト・X 英語 4 ポスト）・投稿順序・投稿後記録チェック欄を 1 冊にまとめた入力です（実投稿・設定変更は未実施）。

## 収録ファイル
- `ANNOUNCEMENT-POST-READY-PACK.md`: 実地確認結果・確定カテゴリ（`Announcements` / `announcements`）・投稿順序・文字数実測表・コピー用最終テキスト・投稿後記録チェック欄
- `test_announcement_post_ready_pack.py`: Discussions 実測情報・全 8 X ポストの文字数上限（`<= 280`）・禁止表現 0・プレースホルダ 0・非公開情報混入 0・URL HTTP 200 許可リスト一致を検証する自動テスト

## テスト実行
```bash
python3 -m unittest discover -s docs/announcement-post-ready-pack-v1 -p 'test_*.py' -v
```
