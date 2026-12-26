# 上流連絡 承認可能直接入力 差分補完 (`23/79 → 24/79`, `+1`)

PR `#832`（HEAD `a91550d5a9e644722e5fb0e93d79cb117b5c1bac`、`23/79`）で `NEEDS_REVIEW` として残っていた 56 件を公開一次資料のみで再実測し、公開受付窓口が確定した **`CONTRIBUTION-25`（`dalibo/postgresql_anonymizer`）の 1 件のみ**を承認可能な直接入力へ昇格させた非重複差分パックです。

- **分子変化**: **`23/79 → 24/79`（+1 件）**
  - **貢献・報告型（25 件）**: **`23/25 → 24/25` READY**（残り 1 件: `CONTRIBUTION-04` `CartoDB/odbc_fdw` は上流 README でアーカイブ・読取専用・新規 Issue 不可を明記しているため要確認維持）
  - **許可取得型（54 件）**: **`0/54` READY（54/54 要確認維持）**（宛先・対象マッピングがオーナー私的マスタ `bbcb6e440e...` のみに保持されているため捏造・転記なし）
- **重複確認**: PR `#832`（`a91550d5a9`）・`#833`・`#834`・`#835` を確認済み。`#832` で `NEEDS_REVIEW` だった `CONTRIBUTION-25` の純差分 1 件のみ収録（重複 **0 件**）。
- **ガバナンス**: `approvedCount=0/79`・`sentCount=0/79`・`externalCommunications=0`・`formalBindingCount=0`・実送信なし・ドラフト PR のみ。

## 今回 READY 化した 1 件（`CONTRIBUTION-25`）

- **上流プロジェクト**: `dalibo/postgresql_anonymizer`（`https://gitlab.com/dalibo/postgresql_anonymizer`、既定ブランチ `latest`）
- **確認済み公開宛先**: `https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items`（`HTTP/2 200` 実測確認済み。`README.md` の `Support` セクションで GitLab 公開 Issue 作成を案内しており、GitLab 側の `/-/issues` → `/-/work_items` 移行に整合）
- **補助公開窓口（`README.md` 記載）**: Matrix `https://matrix.to/#/#anon:dalibo.com` / Discord `https://discord.com/channels/710918545906597938/1427672533104070807`
- **件名案**: `[Info] Unofficial Windows x64 builds & compatibility notes for postgresql_anonymizer (PostgreSQL 15-19)`
- **本文案（英語）**:

```text
Hello PostgreSQL Anonymizer maintainers,

Thank you for maintaining `dalibo/postgresql_anonymizer`. I am sharing a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project (https://github.com/pgextwin/catalog) publishes unofficial Windows x64 binaries, catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL 15-19 extensions, including build and compatibility verification notes for `postgresql_anonymizer`.

- **Project catalog**: https://pgextwin.github.io/catalog/
- **Public repository**: https://github.com/pgextwin/catalog
- **Upstream project**: https://gitlab.com/dalibo/postgresql_anonymizer

This is strictly an informational notice — no action is required on your side. If you have any feedback, prefer specific wording or attribution, or would like to note any Windows-specific caveats we should document for `postgresql_anonymizer`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that immediately.

Best regards,
pgextwin maintainer
```

## 残件（55 件・要確認維持）

1. **`CONTRIBUTION-04`（`CartoDB/odbc_fdw`、1 件）**: GitHub API `archived=true` かつ上流 `README.md` に `ARCHIVED - Read-only: No new issues, pull requests, or changes will be accepted` と明記。オーナー側で見送り／別窓口判断が必要。
2. **`PERMISSION-01` 〜 `PERMISSION-54`（54 件）**: PR `#610`（`privatePermissionReferenceListPublished=false`）の通り、個別宛先・対象マッピングはオーナー私的マスタ（`bbcb6e440e...`）にのみ存在するため、公開一次資料のみでは確定不可。
