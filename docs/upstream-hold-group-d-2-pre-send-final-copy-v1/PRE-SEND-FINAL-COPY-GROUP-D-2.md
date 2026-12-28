# 上流連絡 hold グループ D（スコープ外）2 件 送信前最終文面 マスク済み直接入力パック（2/2・ドラフト）

- **対象**: 上流連絡 `hold` グループ D（スコープ外）全 **2 件（`HOLD-GROUP-D-01`・`HOLD-GROUP-D-02`、0/2 → 2/2 件完了）**
- **累計到達点**: 本パックにより、上流連絡の送信前最終文面準備は **79/79 件**（`ready 24` + `defer 1` + `watch 6` + `hold 48 [A 8 + B 26 + C 12 + D 2]`）に到達します（実送信・承認の増減はなし）。
- **ステータス**: ドラフト／マスク済み送信前最終文面（**実送信なし・正式収録なし・未公開・未署名・未マージ**、全 2 件 `doNotSendByDefault: true`・`approved: false`・`sent: false`）
- **非公開保護**: 公開 staging 側では私的名・未マスク識別子・外部実 URL を一切出さず、全 2 件を `PRIVATE_MASTER_MASKED`＋置換条件付き 5 プレースホルダで維持しています。
- **照合元**: `staging PR #1821`（55 件オーナー判断資料）、`staging PR #1839`・`#1840`・`#1842`・`#1844`・`#1846`（同一形式）

## 1. 対象 2 件サマリー（グループ D 1〜2 / 2 件）

| # | ID | 公開区分 | 対象 | 送信先種別 | 既定判定 | 要置換プレースホルダ |
|---:|---|---|---|---|---|---:|
| 1 | `HOLD-GROUP-D-01` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_OUT_OF_SCOPE_DEFAULT_NO_SEND` | 5 |
| 2 | `HOLD-GROUP-D-02` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_OUT_OF_SCOPE_DEFAULT_NO_SEND` | 5 |

## 2. マスク済み送信前最終文面（例外送信時のみ使用する EN 確定テンプレート）

### 1. `HOLD-GROUP-D-01` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_OUT_OF_SCOPE_DEFAULT_NO_SEND`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ D（スコープ外・全 2 件）の私的マスタ管理対象です。スコープ外案件のため既定は上流連絡不要（実送信 +0 件）です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが例外的に確認または非収録通知の送信を明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{OUT_OF_SCOPE_REASON_OR_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Info] Catalog scope note for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・例外送信時用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions.

We currently treat `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`) as outside the scope of our Windows extension catalog ({{OUT_OF_SCOPE_REASON_OR_QUESTION_SUMMARY}}), and we are not packaging or distributing Windows binaries for it.

No action is needed from your side—if our scope note should be worded differently or if upstream plans change in the future, please feel free to let us know.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 2. `HOLD-GROUP-D-02` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_OUT_OF_SCOPE_DEFAULT_NO_SEND`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ D（スコープ外・全 2 件）の私的マスタ管理対象です。スコープ外案件のため既定は上流連絡不要（実送信 +0 件）です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが例外的に確認または非収録通知の送信を明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{OUT_OF_SCOPE_REASON_OR_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Info] Catalog scope note for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・例外送信時用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions.

We currently treat `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`) as outside the scope of our Windows extension catalog ({{OUT_OF_SCOPE_REASON_OR_QUESTION_SUMMARY}}), and we are not packaging or distributing Windows binaries for it.

No action is needed from your side—if our scope note should be worded differently or if upstream plans change in the future, please feel free to let us know.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

## 3. 未確認事項一覧

1. HOLD-GROUP-D-01〜02（2 件すべて）: 私的マスタ管理対象のため、公開 staging 側では実名・対象リポジトリ／連絡先 URL・対象 PG 範囲・具体的なスコープ外理由（各 5 プレースホルダ）を未確認（推測・露出禁止）。
2. 上流連絡自体の要否（既定は送信不要）: グループ D はスコープ外案件のため通常は上流送信不要（+0 件）。オーナーが「送信不要としてクローズ」するか、例外的に確認連絡を行うかの最終判断が未完了。
3. 送信先スレッドのライブ確認: 例外的に連絡を行う場合は、私的マスタ照合後にアーカイブ状態・既存スレッド有無を確認する必要がある。
4. 全 2 件共通: doNotSendByDefault=true・approved=false・sent=false であり、オーナーの個別明示承認が確定するまで実送信しないこと。

## 4. 送信前チェックリスト（全 2 件共通）

- [ ] オーナーが私的マスタで HOLD-GROUP-D-01〜02 の対象を確認し、「スコープ外・送信不要で確定」するか「例外的に連絡送信」するかを明示判断していることを確認する（既定は送信しない）
- [ ] 例外的に送信する場合のみ、対象リポジトリのアーカイブ状態と既存スレッド有無を直前確認し、不要な新規スレッドを起票しないことを確認する
- [ ] 5 件のプレースホルダ（{{PRIVATE_MASTER_UPSTREAM_PROJECT}}, {{PRIVATE_MASTER_SQL_EXTENSION}}, {{PRIVATE_MASTER_DESTINATION_URL}}, {{PG_MAJOR_RANGE}}, {{OUT_OF_SCOPE_REASON_OR_QUESTION_SUMMARY}}）に未置換の `{{...}}` がゼロであることを確認する
- [ ] 本文に内部エージェント名・非公開リポジトリ情報・誤った断定や過剰な約束が含まれないことを確認する
