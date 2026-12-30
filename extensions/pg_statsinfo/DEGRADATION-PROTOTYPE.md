# pg_statsinfo 18.0 Windows x64 機能差の検証

対象は staging の PG 18.7、上流 add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7。以下の「実装」はコード上の判定であり、Windows 実機での合格を意味しない。プローブは使い捨てクラスタの postgres ロールで実行する。OS のアクセス権は PostgreSQL 実行アカウントに依存し、昇格やカウンターの有効化は行わない。

## 1. デバイス I/O — 試作

QueryDosDeviceW で PhysicalDriveN を列挙し、要求アクセス 0 で開いて IOCTL_DISK_PERFORMANCE を取得する。ボリュームの IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS が単一の範囲を返す場合、表領域の device を N:0 とする。上流はコロンで分割して整数キーを検索するため、同じディスク上の複数ボリュームは一つの行にまとまる。測定範囲はディスク全体である。

BytesRead / BytesWritten は 512 バイト単位、ReadTime / WriteTime は 100 ns から ms に変換する。ReadCount / WriteCount は内部に保持し、QueueDepth は瞬時値。SQL の iototaltime は上流の rq_ticks（重み付き時間）なので読み書きの累積時間の和で近似する。IdleTime を時刻から引いても要求の重なりは表せないため使用しない。上流の 2^32 補正に合わせて下位 32 ビットを使い、前回より小さいときは桁あふれを加算する。ピークは正の経過秒と非減少のセクタ数から計算し、出力後に上流どおりリセットする。初回のピーク・桁あふれは集計初期値 0。多重周回、カウンターのリセット、ディスク番号の再利用は区別できない。

デバイス ACL、ドライバー、性能計測設定により管理者権限が必要な場合がある。失敗時は前回値を再掲せず測定列をすべて NULL にする。PDH PhysicalDisk の英語カウンターも検討したが、ボリュームとの対応が取れない場合は解決せず、インスタンス名の照合や途中の測定元変更による偽の差分も生じ得る。今回は IOCTL に限定した。CI はキー対応、名称、非負値一式または全 NULL を検査し、取得件数と欠測件数を記録する。桁あふれと高負荷時の精度は未検証。

## 2. 負荷 — 試作

PdhAddEnglishCounterW で System の Processor Queue Length を読む。実行待ちスレッド数であり、実行中や割り込み不能待ちを含む Linux の負荷とは異なる。初回成功時の 3 列は同じ実測値。以後は GetTickCount64 の経過時間と時定数 1・5・15 分で指数移動平均を更新する。前回値の重みは exp(-経過時間/時定数)。バックエンドごとの状態で、再接続で消える。スナップショット間の変動は観測できず、長い間隔では直近の標本に偏る。性能カウンターの読み取り権限（環境によって Performance Monitor Users 等）が必要。失敗時は 3 列 NULL で状態を更新しない。CI は新規接続の初期値一致と保存時の非負値または一括欠測を検査する。

## 3. iowait — NULL 化を実装

GetSystemTimes に独立した I/O 待ち時間はない。追加権限でも分離できないため cpu_iowait と overflow_iowait は NULL。デーモンは該当列の整数変換を省き、保存時には libpq の NULL を維持する。リポジトリの両 CPU 傾向関数は分母にもこの列を使うため、Windows 配布用 SQL だけを adapter.ps1 で生成し、現在と前回の合計から欠測分を除く。分母が非正でも statsrepo.div が欠測を 0 に変えないよう分子を検査する。既存リポジトリの関数は自動更新されない。レポーターは平均と文字列表示を使い、NULL は空欄になる。CI は直接取得、2 回の保存、傾向関数の他 3 列の維持を検査する。CPU レポートの目視確認は未実施。

## 4. メモリ — 実装、対応する指標のみ

単位は 1024 バイト。GlobalMemoryStatusEx の ullAvailPhys は再利用可能分を含む。cached は PDH Memory の Standby Cache Normal Priority / Reserve / Core Bytes の合計で、一つでも欠ければ NULL。dirty は Modified Page List Bytes。Linux のファイルキャッシュや未書き戻し量とは範囲が異なり、memfree と cached は重複し得る。buffers は対応値がなく NULL。

swap には公開 API の EnumPageFilesW の TotalInUse を全ページファイルで合算し、システムのページサイズを掛ける。コミット量や使用率からの推計、非公開 NT 構造体を避けた。列挙成功でファイルがなければ 0、失敗なら NULL。PDH は負荷と同じ権限条件で、ページファイル列挙もサービスの制限を受け得る。CI は物理容量との範囲、非負値と欠測、buffers の NULL を検査し、実測値を記録する。

## 5. CPU 情報 — 実装

x64 の __cpuid リーフ 0 からベンダーを取得し、GetActiveProcessorCount で全グループの論理数を数える。GetLogicalProcessorInformationEx のコアとパッケージの全グループマスクを集計する。幅が不均一な場合や総数が合わない場合は表現できない列を NULL にする。仮想環境ではゲストに公開された構成になる。通常は昇格不要。

CPU 0 の ProcessorNameString と ~MHz は KEY_QUERY_VALUE で RegQueryValueExW を使い、型・長さ・文字列終端・正の DWORD を確認する。MHz はレジストリの参考値で瞬間周波数ではない。読み取り拒否や変換不能は NULL としてデーモンにも引き継ぐ。UTF8 以外では ASCII のみ採用する。CI はベンダー、論理数、取得できた各値の正値と構成の積を確認する。複数グループの実機検証は残る。

## 6. WAL と表領域 — 試作

pg_wal が再解析ポイントなら CreateFileW と GetFinalPathNameByHandleW で追跡し、解決できた場合だけ追加行を出す。GetVolumePathNameW と GetDiskFreeSpaceExW でマウント先や UNC の容量を取得する。物理ディスクが特定できなければルート名で識別する。共有先へのアクセス権、長さ制限、非 UTF8 の非 ASCII パス、複数範囲のボリュームでは欠測し得る。CI は initdb --waldir で別ディレクトリを作り、実体の一致、容量、デバイス行との対応を検査する。UNC、別ドライブ、マウントポイントは未実測。

## 7. ログ保守 — 現行方式では安全な既定コマンドを提供できない

上流の既定値は archive_pglog.sh を指す。Windows では空にし、空なら起動を省く。maintenance.c は %l を固定長バッファに直接展開して cmd.exe /c に渡す。空白や & に加え、二重引用符の中でも %変数名% が展開される。切り詰めで引用符が欠ける懸念もある。PowerShell スクリプト側で検査する前にシェルが解釈するため同梱しない。安全な実装にはシェルを介さない専用起動経路、引数境界の保証、実行アカウントのログ読み取り・移動先書き込み権限の検証が必要。手動設定のコマンドには同じリスクが残る。CI は既定値が空であることのみ確認する。
