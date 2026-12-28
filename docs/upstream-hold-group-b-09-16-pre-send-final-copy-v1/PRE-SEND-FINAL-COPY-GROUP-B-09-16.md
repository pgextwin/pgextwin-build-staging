# 上流連絡 hold グループ B（構成部品条件）9〜16 件目 送信前最終文面 マスク済み直接入力パック（8/8・ドラフト）

- **対象**: 上流連絡 `hold` グループ B（構成部品条件・全 26 件）のうち **次の 8 件（`HOLD-GROUP-B-09`〜`HOLD-GROUP-B-16`、累計 16/26 件）**
- **ステータス**: ドラフト／マスク済み送信前最終文面（**実送信なし・正式収録なし・未公開・未署名・未マージ**、全 8 件 `doNotSendByDefault: true`）
- **非公開保護**: 公開 staging 側では私的名・未マスク識別子・実 URL を一切出さず、全 8 件を `PRIVATE_MASTER_MASKED`＋置換条件付き 5 プレースホルダで維持しています。
- **照合元**: `staging PR #1821`（55 件オーナー判断資料）、`staging PR #1839`・`#1840`（前バッチ 1〜8 件目と同一形式、重複ゼロ）

## 1. 対象 8 件サマリー（グループ B 9〜16 / 26 件）

| # | ID | 公開区分 | 対象 | 送信先種別 | 既定判定 | 要置換プレースホルダ |
|---:|---|---|---|---|---|---:|
| 9 | `HOLD-GROUP-B-09` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 10 | `HOLD-GROUP-B-10` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 11 | `HOLD-GROUP-B-11` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 12 | `HOLD-GROUP-B-12` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 13 | `HOLD-GROUP-B-13` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 14 | `HOLD-GROUP-B-14` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 15 | `HOLD-GROUP-B-15` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |
| 16 | `HOLD-GROUP-B-16` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK` | 5 |

## 2. マスク済み送信前最終文面（EN 確定テンプレート＋送信先・リンク・運用ガイド）

### 9. `HOLD-GROUP-B-09` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 10. `HOLD-GROUP-B-10` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 11. `HOLD-GROUP-B-11` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 12. `HOLD-GROUP-B-12` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 13. `HOLD-GROUP-B-13` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 14. `HOLD-GROUP-B-14` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 15. `HOLD-GROUP-B-15` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 16. `HOLD-GROUP-B-16` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_COMPONENT_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ B（構成部品条件・全 26 件のうち 9〜16 件目）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子の記載は禁止とし、オーナーが私的マスタで対象・依存部品条件・送信要否・送信先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 dependency packaging & attribution check for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with signed catalog metadata and third-party license notices.

While evaluating unofficial Windows x64 packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we wanted to confirm a packaging/dependency detail: {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}.

This is strictly an informational check—no Windows build support or maintenance is expected from your side. If you have any preferences regarding dependency attribution, wording, or Windows packaging caveats, we would gladly follow them.

Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

## 3. 未確認事項一覧

1. HOLD-GROUP-B-09〜16（8 件すべて）: 私的マスタ管理対象のため、公開 staging 側では実名・対象リポジトリ URL・対象 PG 範囲・具体的な構成部品条件（各 5 プレースホルダ）を未確認（推測・露出禁止）。オーナーが私的マスタで照合・置換するまで送信不可。
2. 上流連絡の要否判定（PR #1821 記載）: グループ B 26 件は構成部品条件（外部ライブラリ・ランタイム依存・ライセンス通知等）の通過状況に応じて連絡要否自体が変わるため、各件について実送信が必要かどうかのオーナー判断が未完了。
3. 送信先スレッドのライブ確認: 対象リポジトリの既存 Issue / Discussion の有無（重複スレッド起票防止）およびアーカイブ状態の確認は、私的マスタ照合後に実施が必要。
4. 全 8 件共通: doNotSendByDefault=true であり、オーナーの個別明示承認が確定するまで実送信しないこと。

## 4. 送信前チェックリスト（全 8 件共通）

- [ ] オーナーが私的マスタで HOLD-GROUP-B-09〜16 各件の実対象・構成部品条件・上流連絡要否を確認し、送信対象について個別に明示承認していることを確認する（既定は全 8 件とも送信しない）
- [ ] 送信直前に対象リポジトリのアーカイブ状態と既存スレッドの有無を確認し、新規スレッドを誤起票しないことを確認する
- [ ] 5 件のプレースホルダ（{{PRIVATE_MASTER_UPSTREAM_PROJECT}}, {{PRIVATE_MASTER_SQL_EXTENSION}}, {{PRIVATE_MASTER_DESTINATION_URL}}, {{PG_MAJOR_RANGE}}, {{COMPONENT_DEPENDENCY_CONDITION_SUMMARY}}）に未置換の `{{...}}` がゼロであることを確認する
- [ ] 本文に内部エージェント名・非公開リポジトリ情報・提出期限・長期保守保証・正式収録の断定が含まれないことを確認する
- [ ] 送信は元のプロジェクト管理者 GitHub アカウントで行い、返信受領後の記録を私的マスタへ反映する
