# 上流連絡 実送信 実行直接入力パック（79件・実送信 0/79 維持）

**ステータス: 直接入力パック作成のみ（`直接入力 0/79 → 79/79` / `承認 0/79` / `実送信 0/79`）。正式公開 → SEO外部施策（6/6） → オーナー個別承認の順序を厳守し、承認前に実送信しません。実宛先URLおよび本文の私的内容は一切転記していません。**

## 1. 79件の内訳（水増しなし）

| 種別 | #1418 状態 | 実行分類 | 件数 | 送信可否 |
|---|---|---|---:|---|
| 貢献・報告型（`CONTRIBUTION-01..25`） | `ready` | `SENDABLE_AFTER_GATES` | 24 | 正式公開→SEO 6/6→オーナー承認後にバッチ送信可 |
| 貢献・報告型（`CONTRIBUTION-04`） | `defer` | `EXCLUDED_DEFER` | 1 | **送信対象外**（アーカイブ済み読み取り専用） |
| 許可取得型（`PERMISSION-01..54`） | `watch` | `EXCLUDED_WATCH` | 6 | **新規送信対象外**（既投稿公開watch 4件枠＋非公開watch 2件） |
| 許可取得型（`PERMISSION-01..54`） | `hold` | `EXCLUDED_HOLD` | 48 | **送信対象外**（私的正本での宛先・権限・重複照合待ち） |
| **合計** | **全件** | **全分類** | **79** | **重複 `0` / 欠落 `0` / 承認 `0/79` / 実送信 `0/79`** |

### 送信チャネル種別集計（種別のみ・実宛先非転記）

| 送信チャネル種別 | 件数 |
|---|---:|
| `GitHub Discussions` | 2 |
| `GitHub Issues` | 21 |
| `GitLab Work Items (Public Issue Tracker)` | 1 |
| `NONE_ARCHIVED_READ_ONLY` | 1 |
| `existing_thread_only` | 6 |
| `private_route_unverified` | 48 |

## 2. 送信順序・バッチ分け・間隔の目安（送信可能24件）

- **実行順序**: 正式公開（HTTP 200）→ SEO外部施策 6/6（`#1419`）→ オーナー個別承認（`#1418`）→ バッチ順送信（`A1` → `B1`〜`B7` → `C1`）
- **間隔の目安**: 全チャネル合算で直近24時間上限 **3件**、同一バッチ内の送信間隔 **60分以上**、バッチ間隔 **24時間以上**。保留・見送り分の繰り上げ補充は禁止。

| バッチ | 件数 | チャネル種別 | 対象ID（送信順） |
|---|---:|---|---|
| `A1` | 2 | GitHub Discussions | `CONTRIBUTION-12`, `CONTRIBUTION-22` |
| `B1` | 3 | GitHub Issues | `CONTRIBUTION-01`, `CONTRIBUTION-02`, `CONTRIBUTION-03` |
| `B2` | 3 | GitHub Issues | `CONTRIBUTION-05`, `CONTRIBUTION-06`, `CONTRIBUTION-07` |
| `B3` | 3 | GitHub Issues | `CONTRIBUTION-08`, `CONTRIBUTION-09`, `CONTRIBUTION-10` |
| `B4` | 3 | GitHub Issues | `CONTRIBUTION-11`, `CONTRIBUTION-13`, `CONTRIBUTION-14` |
| `B5` | 3 | GitHub Issues | `CONTRIBUTION-15`, `CONTRIBUTION-16`, `CONTRIBUTION-17` |
| `B6` | 3 | GitHub Issues | `CONTRIBUTION-18`, `CONTRIBUTION-19`, `CONTRIBUTION-20` |
| `B7` | 3 | GitHub Issues | `CONTRIBUTION-21`, `CONTRIBUTION-23`, `CONTRIBUTION-24` |
| `C1` | 1 | GitLab Work Items (Public Issue Tracker) | `CONTRIBUTION-25` |

## 3. 送信対象外（defer 1 / watch 6 / hold 48）の除外条件と再判定条件

- **`defer`（1件: `CONTRIBUTION-04`）**: 除外条件＝上流リポジトリがアーカイブ済み読み取り専用（`#845`）。再判定条件＝上流のアーカイブ解除・書き込み可能化を一次情報で確認し、オーナーが新規草案と送信を明示承認した場合のみ。
- **`watch`（6件: 公開watch 4件枠 `PERMISSION-05/34/43/45` ＋ 非公開watch 2件 `PERMISSION-20/24`）**: 除外条件＝既存スレッドで返信・更新待ち（新規スレッド作成・初報再送・催促を禁止）。再判定条件＝既存スレッドに上流メンテナから明確な返信・質問・追加依頼があり、私的正本照合のうえオーナーが同一スレッドへの返信コメントを個別再承認した場合のみ。
- **`hold`（48件: `receiptPR`あり44件＋個別`receiptPR`未確認4件 `PERMISSION-03/36/41/54`）**: 除外条件＝公開stagingから実宛先・権限範囲・送信履歴が未照合（`private_route_unverified`）。再判定条件＝正式公開・SEO 6/6完了後、オーナーが私的正本で宛先・権限・本文・既投稿watch 4件及び既存送信との非重複を確認し、ID昇順で1件ずつ明示承認した場合のみ。

## 4. 送信証跡の記録項目（全79件共通テンプレート・現在 `NOT_SENT`）

| フィールド | 意味 | 現在値 |
|---|---|---|
| `sentAtUtc` / `sentAtJst` | 送信完了日時（UTC / JST） | `null` |
| `postedThreadUrlOrId` | 投稿先スレッドURLまたは受付ID（私的台帳記録用） | `null` |
| `replyWatchStartedAtUtc` | 返信監視開始日時（UTC） | `null` |
| `ownerApprovalReceiptId` | オーナー個別承認票の識別子 | `null` |
| `sendResultStatus` | 送信結果ステータス | `NOT_SENT` |

## 5. 返信監視の周期とエスカレーション条件

- **監視周期**:
  - `immediatePostSend`: 送信直後に投稿完了とHTTP/UI反映を確認し、非公開受領台帳へ記録
  - `beforeNextSend`: 次の1件を送信する直前に直前スレッドの返信・閉鎖・制限有無を確認
  - `days1To7`: 送信日から7日間は毎日1回、返信・閉鎖・拒否・ラベル変更を確認
  - `afterDay7`: 8日目以降は週1回、応答有無を確認（無回答を許可とみなさず、催促しない）
  - `watchExistingOnly`: watch 6件は既存スレッドの更新確認のみ実施（新規スレッド作成・初報再送禁止）
- **エスカレーション・即時停止条件**:
  - 上流メンテナからの拒否・非掲載要望・削除要請を受けた場合（即時後続停止・対応をオーナーへ報告）
  - 重複投稿の疑い・既存スレッドの見落としが発覚した場合（即時停止・証跡確認）
  - 宛先変更・リポジトリ移転/アーカイブ化・公開撤回が検知された場合（即時停止・再承認待ち）
  - 誤記または非公開情報の混入が発覚した場合（即時停止・是正後に再承認）
  - 先方のレート制限・投稿拒否・送信結果不明エラーが発生した場合（自動再試行せず停止し証跡確認）

## 6. 全79件 実行一覧（チャネル種別のみ・実宛先/私的本文非転記）

| # | ID | 種別 | 実行分類 | 送信順 | バッチ | 送信チャネル種別 | Watch照合 | `#1092`重複確認 | 送信状態 |
|---:|---|---|---|---:|---|---|---|---|---|
| 1 | `CONTRIBUTION-01` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 3 | `B1` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 2 | `CONTRIBUTION-02` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 4 | `B1` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 3 | `CONTRIBUTION-03` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 5 | `B1` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 4 | `CONTRIBUTION-04` | `contribution_or_report` | `EXCLUDED_DEFER` | — | `EXCLUDED_DEFER` | `NONE_ARCHIVED_READ_ONLY` | `NONE` | なし | `NOT_SENT` |
| 5 | `CONTRIBUTION-05` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 6 | `B2` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 6 | `CONTRIBUTION-06` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 7 | `B2` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 7 | `CONTRIBUTION-07` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 8 | `B2` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 8 | `CONTRIBUTION-08` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 9 | `B3` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 9 | `CONTRIBUTION-09` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 10 | `B3` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 10 | `CONTRIBUTION-10` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 11 | `B3` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 11 | `CONTRIBUTION-11` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 12 | `B4` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 12 | `CONTRIBUTION-12` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 1 | `A1` | `GitHub Discussions` | `NONE` | 要確認 | `NOT_SENT` |
| 13 | `CONTRIBUTION-13` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 13 | `B4` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 14 | `CONTRIBUTION-14` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 14 | `B4` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 15 | `CONTRIBUTION-15` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 15 | `B5` | `GitHub Issues` | `NONE` | なし | `NOT_SENT` |
| 16 | `CONTRIBUTION-16` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 16 | `B5` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 17 | `CONTRIBUTION-17` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 17 | `B5` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 18 | `CONTRIBUTION-18` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 18 | `B6` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 19 | `CONTRIBUTION-19` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 19 | `B6` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 20 | `CONTRIBUTION-20` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 20 | `B6` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 21 | `CONTRIBUTION-21` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 21 | `B7` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 22 | `CONTRIBUTION-22` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 2 | `A1` | `GitHub Discussions` | `NONE` | 要確認 | `NOT_SENT` |
| 23 | `CONTRIBUTION-23` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 22 | `B7` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 24 | `CONTRIBUTION-24` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 23 | `B7` | `GitHub Issues` | `NONE` | 要確認 | `NOT_SENT` |
| 25 | `CONTRIBUTION-25` | `contribution_or_report` | `SENDABLE_AFTER_GATES` | 24 | `C1` | `GitLab Work Items (Public Issue Tracker)` | `NONE` | なし | `NOT_SENT` |
| 26 | `PERMISSION-01` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 27 | `PERMISSION-02` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 28 | `PERMISSION-03` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 29 | `PERMISSION-04` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 30 | `PERMISSION-05` | `permission_request` | `EXCLUDED_WATCH` | — | `EXCLUDED_WATCH` | `existing_thread_only` | `PUBLIC_WATCH_POOL_4_OF_6` | なし | `NOT_SENT` |
| 31 | `PERMISSION-06` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 32 | `PERMISSION-07` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 33 | `PERMISSION-08` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 34 | `PERMISSION-09` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 35 | `PERMISSION-10` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 36 | `PERMISSION-11` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 37 | `PERMISSION-12` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 38 | `PERMISSION-13` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 39 | `PERMISSION-14` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 40 | `PERMISSION-15` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 41 | `PERMISSION-16` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 42 | `PERMISSION-17` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 43 | `PERMISSION-18` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 44 | `PERMISSION-19` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 45 | `PERMISSION-20` | `permission_request` | `EXCLUDED_WATCH` | — | `EXCLUDED_WATCH` | `existing_thread_only` | `NON_PUBLIC_WATCH_2_OF_6` | なし | `NOT_SENT` |
| 46 | `PERMISSION-21` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 47 | `PERMISSION-22` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 48 | `PERMISSION-23` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 49 | `PERMISSION-24` | `permission_request` | `EXCLUDED_WATCH` | — | `EXCLUDED_WATCH` | `existing_thread_only` | `NON_PUBLIC_WATCH_2_OF_6` | なし | `NOT_SENT` |
| 50 | `PERMISSION-25` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 51 | `PERMISSION-26` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 52 | `PERMISSION-27` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 53 | `PERMISSION-28` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 54 | `PERMISSION-29` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 55 | `PERMISSION-30` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 56 | `PERMISSION-31` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 57 | `PERMISSION-32` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 58 | `PERMISSION-33` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 59 | `PERMISSION-34` | `permission_request` | `EXCLUDED_WATCH` | — | `EXCLUDED_WATCH` | `existing_thread_only` | `PUBLIC_WATCH_POOL_4_OF_6` | なし | `NOT_SENT` |
| 60 | `PERMISSION-35` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 61 | `PERMISSION-36` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 62 | `PERMISSION-37` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 63 | `PERMISSION-38` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 64 | `PERMISSION-39` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 65 | `PERMISSION-40` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 66 | `PERMISSION-41` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 67 | `PERMISSION-42` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 68 | `PERMISSION-43` | `permission_request` | `EXCLUDED_WATCH` | — | `EXCLUDED_WATCH` | `existing_thread_only` | `PUBLIC_WATCH_POOL_4_OF_6` | なし | `NOT_SENT` |
| 69 | `PERMISSION-44` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 70 | `PERMISSION-45` | `permission_request` | `EXCLUDED_WATCH` | — | `EXCLUDED_WATCH` | `existing_thread_only` | `PUBLIC_WATCH_POOL_4_OF_6` | なし | `NOT_SENT` |
| 71 | `PERMISSION-46` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 72 | `PERMISSION-47` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 73 | `PERMISSION-48` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 74 | `PERMISSION-49` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 75 | `PERMISSION-50` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 76 | `PERMISSION-51` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 77 | `PERMISSION-52` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 78 | `PERMISSION-53` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
| 79 | `PERMISSION-54` | `permission_request` | `EXCLUDED_HOLD` | — | `EXCLUDED_HOLD` | `private_route_unverified` | `NONE` | なし | `NOT_SENT` |
