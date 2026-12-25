# 正式公開後の外部施策／PGPORT／上流連絡の統一準備票

**実行禁止・準備のみ（NO-GO）**。中央63拡張、診断296/296・失敗修正待ち0・正式0/296。非収録29・許可取得型54の扱いは変更しない。正式収録、公開、署名、マージ、dispatch、repo操作、アカウント操作、外部送信、投稿、課金は行わない。新しいgate・正式合否条件を追加しない。

## 1. 既存決定と順序（#608を変更しない）

12/23 14:13 JSTのowner決定および12/25 19:19 JSTの依頼から、順序は次のまま。

1. 既定の正式収録／公開の最終確認、明示承認、正式公開と正規匿名readback。実新ID、正式asset、署名と実CLI/site/feedの既定の確認を使用。現在formal0/296のため後続はHOLD。
2. 公開後の**SEO外部施策とPGPORT動的除外回避ガードの両方**（2系統を並行）。PGPORTは別担当の実コード挿入点・実行範囲の準備を参照し、ここで再実装・追加gate化しない。外部施策は各許可を得た範囲のみ後日実施。既ownerが明示的な保留を認めた場合だけ既存の記録に反映し、自動で完了扱いしない。
3. その後に上流新規連絡（貢献・報告型と許可取得型）。各件の具体的な必要性、対象版・範囲、宛先、本文、添付、掲載先／利用アカウントの明示承認を私的正本で確認。外部送信は自動化しない。既投稿の返信監視6件はこの新規送信順序の対象外の既存read-only作業であり追送・催促を行わない。

## 2. SEO外部施策（6種別の準備、実施0）

旧public catalogの[検索発見性PR #691](https://github.com/pgextwin/catalog/pull/691) はmerged、merge commit `0fb69bcae17c68da09951b0f987bb2671f948d4c`、旧現main `69cebbe314d2f0ae44406d215c6184c30ded020b` の[既存手順](https://github.com/pgextwin/catalog/blob/69cebbe314d2f0ae44406d215c6184c30ded020b/docs/catalog-search-readiness.md) 実blob `89ee26dec76a1b57c767ad33994f5f38ba0760d8` readback。旧サイトでのrobots/canonical/日英alternate/sitemap/静的導線・現行ledgerのdownload URL等の既定方針を再利用する。旧PRの公開時検査は新サイトの配布・検索エンジンindex・順位を証明しない。新正式候補の実URL/新repo/新CLI assetは未確定。

| 項目 | 今の準備（後日に必要な正規入力） | 後日、承認範囲で記録するもの |
|---|---|---|
| Search Console | 最終host・canonical・robotsとsitemapの一致。運用中propertyがあれば重複作成しない。新property、所有者情報、検証方法は未指定 | 正規propertyの範囲、sitemap送信結果、必要なURL確認・問題。indexや検索順位の保証ではない |
| Bing Webmaster Tools | 同じ実正式URL。既propertyの有無は未確認、account間importを推定しない | 正規propertyと実送信結果・エラー |
| winget | CLI1.0の実公開Release、版、architecture、正確なasset URL/size/SHA、license、実配布形態。既listing／識別子・現時点規則は後日確認し重複を避ける。[公開repo](https://github.com/microsoft/winget-pkgs) | 既識別子又は承認された新識別子、実manifestと承認済投稿結果。未検証install機能を宣言しない |
| Scoop | 実CLI1.0 version・asset URL/hash・exe・実動作とlicense。使用bucket/識別子は未選定。[公式repo](https://github.com/ScoopInstaller/Scoop) | 適切なroute、重複確認と実承認済のexact manifest／投稿結果 |
| awesome-postgres | 実範囲を誇張しない短い説明・正式canonical URL、既entryの確認。[公開repo](https://github.com/dhamaniasad/awesome-postgres) | approverが認める行/URL/掲載先・実結果。上流endorsementは推定しない |
| Analytics | 最終siteの実所有範囲と既propertyの有無、必要最小の非識別情報と適用するprivacy/consentを確定。actual計測IDやaccount情報を記録・公開しない | 承認された実設定／読戻し、不要なら明示保留。既他プロジェクトの計測IDを流用しない |

上記6種は作業種別、製品ゲートや実Run数ではない。外部サービスの既account/登録/掲載の状態は今回未確認。実投稿・登録・更新を伴わないため今は新規許可要求不要。正式公開後、実対象と本文が確定した段階でのみ個別許可を求める。

## 3. 上流連絡：単一の私的正本79行を維持

既存の私的統合原本（27,412B、SHA-256 `bbcb6e440e43065e4c4d81cbfbd2cec1bc077e659dada369162c3a76d4f465c8`）を実復元して外装SHA・CRC6/6・内部SHA5/5一致。79行の固有キー79/79、許可取得型54／貢献・報告型25、両型交差0。原本全79行はprivateAudienceOnly／publicExport=false・contactAuthorized=false。既存の私的正本を別々に分割したり新規許可済みの一覧にしない。以前の非公開準備指定を尊重し、public stagingへは **匿名row index79行**（種別ごと固定ordinal、actual/approval空、送信禁止）、公開されているsource repo/issue参照だけの補助索引を載せる。既存正本の実対象マッピングと本文、私的連絡先、アカウント、優先度、非公開のやり取り、権利上の詳細、private原本の内容・アクセス先はこのdraftへ出さない。

| 区分 | 既存件数 | 現時点の扱い |
|---|---:|---|
| 許可取得型 | **54** | 実連絡許可0。各権利条件（Windows build/patch・binary再配布・license/NOTICEなど）を対象版で区別し、実際の公開repo/issue参照を確認できた46件の対応も私的正本内保持。残8のrepo/issue参照は未確定、連絡先を推測しない |
| うち既投稿返信監視 | **6（54の内数）** | 既定read-only、再投稿・催促禁止。4件に既公開issue/PR参照、残2件の非公開／未確認参照は出さない。返信や公開記事を配布権利としない |
| 貢献・報告型 | **25** | 既存調査の範囲だけ。公開source repo確認25/25（GitHub24、anonのGitLab1は現公開GitLabと旧実manifest hostで照合）。実改変必要性・既上流修正・既maintainer threadを後日確認。既maintainer thread6件は我々の投稿とは見なさない |
| 合計 | **79一意行** | 連絡許可0、実送信0、新規送信数にmonitor6を加算しない。以前の具体的な入手経路不可判定1はqueue外のまま一般化しない。pg_stat_kcacheも中央63/296へ自動昇格しない |

読み戻しで公開repo/issue reference71/79（GitHub70、GitLab1）を確認、同一public repo重複0。公開存在確認は現在の権利判断や新規destination承認ではない。許可対象54は非公開準備の指定により公開一覧へ実対応を展開せず、匿名79行とprivate正本固定位置で管理する。公開source-only索引は貢献25件の正式公開source URLと既公開thread4件のみを独立記載（私的宛先・送信指示なし、ordinalとsource URLを自動結合しない）。実運用の正本は既存private 79行一つ。私的正本への照合は種別ordinal＋private実キーの一致を確認してから行う。

### 後日、1件ずつ検討する実務（新gateではない）

- 貢献・報告型：現在のupstream版・公開issue/PR・対応済みかを確認し、最小の再現可能な変更又は事実報告を私的に用意。診断296/296は上流機能の全一致やupstream mergeを証明しない。相手の既スレッドがあれば重複しない。
- 許可取得型：版、著作権者、頒布する具体物、既license grant、要権利確認の範囲を分ける。上流repoが公開・source利用可という事実だけでWindows patch或いはWindows binary再配布を許可済扱いしない。回答なし／あいまいな返信を許諾にしない。
- 新規連絡は順序1–2成立後、ownerがexact draft・相手／投稿先・利用主体・添付等を承認したものだけ。送信/投稿結果・URL・その権利回答は既存private master一つへ追記し重複を防ぐ。表の期待値やpublic URL、ordinal、フラグから自動送信しない。

## 4. 残HOLDと結果

供給非依存の6 SEO項目の準備票と匿名79行（54/25）の統一索引を用意。過去私的原本の既存準備を新規候補や正式収録として加算しない。実施件数は外部施策0、実新規送信0、個別連絡承認0、正式0/296。既返事監視6は増加なし。実公開／匿名読戻し・PGPORT別件の実検証と個別外部操作の許可は従前HOLD、現時点で外部施策のアカウントや許可の追加照会は不要。未知の公開参照8は個別連絡が必要になった段階で私的確認（今は送信不可）。正式公開・署名・merge・dispatch・外部投稿／送信／設定／課金は実行しない。
