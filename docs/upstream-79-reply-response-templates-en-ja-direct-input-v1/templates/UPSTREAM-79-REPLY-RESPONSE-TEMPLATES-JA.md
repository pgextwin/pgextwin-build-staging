# 上流連絡79件 返信対応テンプレート文案（JA）

- **位置づけ**: **許可取得型**（54件：`watch 6`＋`hold 48`）および **貢献・報告型**（25件：`ready 24`＋`defer 1`）の双方で使える、自然で丁寧な日本語返信テンプレート（`RT-01`〜`RT-10`）。
- **基準PR**: `#1418`（`460f6eca`）、`#1420`（`2c2a36ab`）、`#1505`（`32fe2122`）、`#1515`（`bbdbee0a`）。
- **送信前ルール**: 自動返信は厳禁。必ずオーナー確認を経て、`null` トークンを実測・確認済みの事実へ置換したうえで送信すること（個人メールアドレス非公開・`mailto:` 0件、セキュリティ連絡は GitHub Private Vulnerability Reporting・一般相談は GitHub Discussions を案内）。
- **進捗分子**: 上流返信対応テンプレート直接入力 **`0/1 → 1/1`件 ready**（上流承認 **`0/79`**・実送信 **`0/79`**・返信監視実稼働 **`0/79`** 維持）。

---

### RT-01: 感謝と確認
- **対象区分**: 両区分（許可取得型・貢献／報告型）

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` について、`{{UPSTREAM_THREAD_URL}}` にてご返信いただきありがとうございます。いただいた内容を拝見し、ご方針に沿って対応いたします。

今後もお気づきの点やご要望がありましたら、いつでもお知らせください。

pgextwin メンテナ一同

---

### RT-02: 許可が得られた場合
- **対象区分**: 許可取得型

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` の Windows バイナリ収録をご快諾いただき、誠にありがとうございます。日頃のメンテナンスと温かいご配慮に感謝申し上げます。

ライセンスおよび帰属表記（`{{LICENSE_OR_NOTICE_TEXT_REF}}`）を正確に保持したうえで対応し、今後ご要望や方針変更があれば速やかに反映いたします。

pgextwin メンテナ一同

---

### RT-03: 許可が得られなかった場合
- **対象区分**: 許可取得型

`{{UPSTREAM_MAINTAINER_NAME}}` 様

ご多忙のところご返信いただき、明確にご判断をお知らせくださりありがとうございます。ご意向を尊重し、`{{EXTENSION_NAME}}` のバイナリビルドおよび再配布は行いません。

今後重複してご連絡することのないよう管理台帳へ記録いたします。お時間をいただきありがとうございました。

pgextwin メンテナ一同

---

### RT-04: 条件付き許可の確認
- **対象区分**: 許可取得型

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` についてご返信いただき、条件をご提示くださりありがとうございます。いただいた以下の条件を遵守して進める認識です。

- `{{UPSTREAM_CONDITION_SUMMARY}}`

着手前に、認識の相違や表記上の追加ご要望がないか念のためご確認いただけますと幸いです。

pgextwin メンテナ一同

---

### RT-05: ライセンス表記・NOTICEの確認
- **対象区分**: 両区分

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` のライセンス・帰属表記についてご確認ありがとうございます。著作権表示を改変せず、`{{LICENSE_OR_NOTICE_TEXT_REF}}` に基づくライセンス本文および NOTICE 表記をそのまま同梱する方針です。

ご希望の表記形式や公式リンク指定がございましたら、あわせて反映いたしますのでお知らせください。

pgextwin メンテナ一同

---

### RT-06: 追加情報の依頼
- **対象区分**: 両区分

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` についてご返信いただきありがとうございます。誤解のない正確な記載とするため、以下の点について差し支えない範囲でご確認いただけますでしょうか。

- `{{REQUESTED_DETAIL_SUMMARY}}`

お急ぎではありませんので、ご返答をいただくまで作業は保留のまま待機いたします。

pgextwin メンテナ一同

---

### RT-07: 保留・後日回答
- **対象区分**: 両区分

`{{UPSTREAM_MAINTAINER_NAME}}` 様

ご連絡いただきありがとうございます。現時点で `{{EXTENSION_NAME}}` のご確認が難しい旨、承知いたしました。

本件は保留とし、催促のご連絡は控えさせていただきます。差し支えなければ `{{FOLLOWUP_TARGET_DATE}}` ごろに改めてお伺いするか、`{{UPSTREAM_THREAD_URL}}` にてご都合のよい際にご連絡いただけるまでお待ちいたします。

pgextwin メンテナ一同

---

### RT-08: 誤解の訂正
- **対象区分**: 両区分

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` に関するご懸念をお知らせいただきありがとうございます。前回の説明に分かりにくい点があり失礼いたしました。以下の通り訂正・補足いたします。

- pgextwin は Windows x64 向けバイナリ配布を行う独立したコミュニティプロジェクトであり、公式プロジェクトの承認・提携を示すものではありません。
- 補足事項: `{{REQUESTED_DETAIL_SUMMARY}}`

記載内容に修正や削除すべき点がありましたら、速やかに対応いたしますのでお知らせください。

pgextwin メンテナ一同

---

### RT-09: 収録見送りの受諾
- **対象区分**: 両区分

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{EXTENSION_NAME}}` についてご意向をお知らせいただきありがとうございます。ご判断を尊重し、pgextwin へのバイナリ収録は見送ります。

利用者向けの非収録一覧ページへ記載する場合もバイナリ配布は一切行わず公式リポジトリへの参照のみとしますが、一覧記載自体を控えるご希望があれば非掲載といたします。ご希望をお知らせください。

pgextwin メンテナ一同

---

### RT-10: 公開後の案内
- **対象区分**: 両区分

`{{UPSTREAM_MAINTAINER_NAME}}` 様

`{{UPSTREAM_THREAD_URL}}` でのやり取りの続報として、`{{EXTENSION_NAME}}`（`{{PUBLIC_RELEASE_VERSION}}`）の公開・反映を `{{PUBLIC_RELEASE_DATE}}` に実施しましたのでご報告いたします。

- `{{PUBLIC_CATALOG_PAGE_URL}}`

表記・リンク・互換性情報などに修正すべき点がありましたら、本スレッドまたは GitHub Discussions よりお知らせいただければ速やかに修正いたします。

pgextwin メンテナ一同

---

## 本テンプレート内の未確定 `null` トークン一覧（10件）

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{UPSTREAM_MAINTAINER_NAME}}` | `null` | 実スレッド上で確認された公開メンテナ名または GitHub ハンドル。 |
| `{{EXTENSION_NAME}}` | `null` | 承認済み79件台帳における該当 PostgreSQL 拡張名。 |
| `{{UPSTREAM_THREAD_URL}}` | `null` | やり取り中の上流 Issue / Discussion / PR の実URL。 |
| `{{UPSTREAM_CONDITION_SUMMARY}}` | `null` | 上流メンテナから提示された具体的な条件の要約（事実のみ）。 |
| `{{LICENSE_OR_NOTICE_TEXT_REF}}` | `null` | リポジトリ上で実測確認したライセンス表記・NOTICE 参照先。 |
| `{{REQUESTED_DETAIL_SUMMARY}}` | `null` | 確認したい具体的な技術・方針項目。 |
| `{{FOLLOWUP_TARGET_DATE}}` | `null` | 保留案件を再確認するオーナー承認済みの目安日（YYYY-MM-DD）。 |
| `{{PUBLIC_CATALOG_PAGE_URL}}` | `null` | 正式公開後のカタログまたは非収録ページの匿名 HTTP 200 実URL。 |
| `{{PUBLIC_RELEASE_VERSION}}` | `null` | 正式公開後に確定したリリースバージョン表記。 |
| `{{PUBLIC_RELEASE_DATE}}` | `null` | 確定した正式公開日または更新日（YYYY-MM-DD）。 |
