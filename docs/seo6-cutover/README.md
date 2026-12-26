# 公開後に使う6件の入力

2026年12月27日 JST。#830 の更新案。凍結版 095ebfc6 の対象は Windows x64、PostgreSQL 15〜19、63拡張、延べ296組。対象外29件は別枠。CLI 1.0 の操作は list、download、verify、install。全拡張が全版に対応するとは限らない。

準備は6件、外部実施は0件。#1088 の承認0/1、新ID 0/2、正式公開0/296。正式公開 → SEO → 上流連絡の順を守る。上流79件の承認・送信はともに0。以下のアカウント操作、公開設定、サイト反映、送信、外部PRはすべてオーナー専用。各操作の直前に承認を確認する。今は実行しない。

## 公開後の照合と置換

1. #1090 の新設記録と、名前・数値IDの両方で取得した公開リポジトリ情報を照合する。旧2件、候補2件、転送先、片方だけの切替は不可。BUILD_ID と BUILD_URL は identity の build、CATALOG_ID と CATALOG_URL は catalog の順に入る。後者のURLは配布元と紹介先にも使う。build は296組の公開元と照合する。
2. 新 catalog の Pages 設定、site/inputs.json の siteBaseUrl、公開ページの canonical から SITE を決める。末尾の / とサブパスを保つ。匿名でトップ、英語・日本語ページ、SITE に sitemap.xml を連結したURLが200、全 loc が同じ範囲で canonical と一致し、クロール可能なことを確認。公開件数、対象外一覧、CLI のヘルプが上記と違えば止める。
3. 新 catalog の正式リリースで cli-v の後を VERSION、x64 の pgextwin.exe の実リンクを EXE にする。公開済み検証情報と SHA256SUMS.txt の該当行、Get-FileHash .\pgextwin.exe -Algorithm SHA256 を突き合わせて SHA256 を入れる。CLI の配布許諾と LICENSE、発行者名も確認する。#830 の配布規則は仮定。タグ、場所、形式、チェックサム名が異なれば自動更新も含めて再設計する。URLを推測して埋めない。
4. inputs.json の bindings のキー10個を非公開の別JSONにコピーし、説明を実値の文字列に置換する。GA_ID は下記の公開測定IDだけ。認証情報、確認ファイル、管理用の鍵は入れない。二重波括弧の29か所が置換対象。個別作業には該当欄だけ使える。全件出力は全値確定後に行う。

このディレクトリで Python 3 の通常モードを使う。1行目は標準ライブラリだけのオフライン検査。2行目は PyYAML が必要。出力先は未作成の非公開ディレクトリにする。

```sh
python3 test_inputs.py
python3 test_inputs.py /private/bindings.json /private/output
```

resolved.json は照合用で外部に出さない。検査は原稿のハッシュと既知の秘密情報形式も確認する。編集時は全文を再審査してハッシュを更新する。実在性・権限・外部審査は別に確認する。

## オーナーの作業

### 1. [Search Console](https://support.google.com/webmasters/answer/10432366)

管理用Googleアカウントでプロパティを追加し、URLプレフィックスに search.property を指定する。既存なら所有権を再点検する。HTMLファイル方式で取得したファイルを名前・内容そのままでサイト生成時に公開ルート直下へコピーする。プロパティURLとファイル名を連結し、匿名GETで転送なしの200と内容一致を確認。「確認」を押し、ファイルを残す。「サイトマップ」で search.sitemap を送信する。プレフィックス表示済みなら sitemap.xml だけ入力。成功、検出数1以上、代表ページの公開URLテストを確認する。

### 2. [Bing Webmaster Tools](https://www2.bing.com/webmasters/help/add-and-verify-site-12184f8b)

管理用Microsoftアカウントで「サイトの追加」から Search Console インポートを選ぶ。上記所有者で連携範囲を確認し、bing.property だけを選択。パスを含めて一致し確認済みになったら、サイトマップ一覧に bing.sitemap が未登録の場合だけ送信する。処理成功とURL検査で実ページ取得を確認する。

### 3. [WinGet](https://learn.microsoft.com/en-us/windows/package-manager/package/winget-validation)

管理用GitHubで channels.winget.target の既存ID・申請中PRを検索する。新規なら fork の専用ブランチに directory 配下の YAML 3枚だけを置く。現行スキーマ対応を確認し、隔離した Windows x64 でそのディレクトリを指定して winget validate --manifest と winget install --manifest を実行。ローカルマニフェストが許可された環境を使う。pgextwin --help とアンインストールを確認後、元リポジトリへPR。自動検査と公開後の winget show --id pgextwin.pgextwin -e で版を確認する。

### 4. [Scoop Main](https://github.com/ScoopInstaller/Main#main-criteria)

GitHub の目安は500 stars または150 forks。新設先で普及条件を満たさなければ保留。安定最新版の無制限版であること、全 bucket と申請中PRに重複がないことを確認する。管理用GitHubで対象を fork し、専用ブランチの bucket/pgextwin.json に出力を置く。[投稿手順](https://github.com/ScoopInstaller/.github/blob/main/.github/CONTRIBUTING.md) に従い checkver.ps1 pgextwin と -Update -Force で同じ版、URL、ハッシュになるか確認。リリース一覧にCLIタグが見えなければ停止。隔離環境で scoop install .\bucket\pgextwin.json、pgextwin --help、scoop uninstall pgextwin と bucket テストを通し、scoop.title でPR。掲載後に scoop info pgextwin で確認する。

### 5. [awesome-postgres](https://github.com/dhamaniasad/awesome-postgres/blob/master/CONTRIBUTING.md)

管理用GitHubで保守状況、認知・採用実績、本番利用、安定品質、認められたOSSライセンスを確認できるまで保留。README と未決PRを再検索。対象を fork し、README.md の CLI 節で pgcli と pgfence の間に awesome.entry を1行だけ追加する。リンク先の匿名閲覧を確認し、title と body で1件だけPR。掲載先の行とリンクを再確認する。

### 6. [Analytics](https://support.google.com/analytics/answer/14183469)

GA4 は選択案。採用、通知・同意、保持期間の承認前は計測しない。Google Analytics の管理画面で管理対象アカウントを選び、既存設定を照合。未作成ならプロパティ pgextwin を作り、承認済みの時間帯・通貨と事業情報を入力。「データストリーム」→「ウェブ」で HTTPS と残りのURLを分け、catalog production を登録する。測定IDを GA_ID に転記。拡張計測は不要なら無効化する。手動インストール用Googleタグを本番の共通 head に1回だけ入れ、対象パスと同意を確認してから読み込む。個人情報をURL等から送らない。拒否時とステージングで通信ゼロ、同意時にリアルタイムで1閲覧につき page_view が1回だけ届くことを確認する。

各件の日時、対象、受付結果と最終確認を非公開台帳に分けて記録する。申請や検査だけで掲載済みにしない。
