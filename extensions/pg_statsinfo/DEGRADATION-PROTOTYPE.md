# pg_statsinfo 18.0 Windows x64 機能差の検証

対象は staging の PG 18.7、上流 add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7。以下の「実装」はコード上の判定であり、Windows 実機での合格を意味しない。プローブは使い捨てクラスタの postgres ロールで実行する。OS のアクセス権は PostgreSQL 実行アカウントに依存し、昇格やカウンターの有効化は行わない。

## Windows 実装の比較

参照元は EnterpriseDB/system_stats v4.1 のローカルソース（windows/ 以下）。以下は設計上の比較で、過去の Run は連続採取・探索範囲拡大前の結果である。

- load_avg.c は初回に PdhCollectQueryDataEx と RegisterWaitForSingleObject を設定する。ここでは同じ周期でタイマーから PDH を同期収集する。通知の有無に依存せず収集失敗を各回で判定できる。参照元の初期値 0 や失敗時の値の据え置きは採用しない。
- io_analysis.c は 0～32 を直接探索する。要求アクセス 0、FILE_SHARE_READ | FILE_SHARE_WRITE は既存コードと一致する。参照元の時間の除数 10,000,000 は秒換算なので、ms 列には 10,000 を維持する。
- memory_info.c の GlobalMemoryStatusEx による物理容量・利用可能量は共通。ullTotalPageFile / ullAvailPageFile はコミット上限・余力を表し、物理 RAM も関係するため差分をページファイル使用量にできない。参照元でも swap は NULL。standby と modified は本試作独自の実測で、buffers 相当の取得例はない。
- cpu_usage_info.c の WMI プロセッサ時間率でも I/O 待ちは分離されない。Windows 用ログ保守コマンドの実装例も見当たらず、iowait は NULL、保守の既定値は空を維持する。
- cpu_info.c の Win32_Processor と disk_info.c の Win32_Volume を比較した。ベンダー、モデル、周波数、構成、容量は既存 API で取得済み。MaxClockSpeed とレジストリの MHz は意味が異なり、ボリューム容量から物理ディスクの対応も得られないため WMI 依存は追加しない。

## 1. デバイス I/O — 試作

QueryDosDeviceW で PhysicalDriveN を列挙する。バッファは 65,536 WCHAR から ERROR_INSUFFICIENT_BUFFER 時のみ倍増し、最大 1,048,576 WCHAR とする。列挙失敗または物理ドライブ 0 件なら PhysicalDrive0～32 を同じ IOCTL → PDH の順で試す。列挙成功で 1 件以上なら列挙分のみを対象とし、32 超の番号も維持する。部分的に見えない番号は補完しない。測定に成功した場合のみ登録する。IOCTL では要求アクセス 0 で開いて IOCTL_DISK_PERFORMANCE を取得する。ボリュームの IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS が単一の範囲を返す場合、表領域の device を N:0 とする。上流はコロンで分割して整数キーを検索するため、同じディスク上の複数ボリュームは一つの行にまとまる。測定範囲はディスク全体である。

BytesRead / BytesWritten は 512 バイト単位、ReadTime / WriteTime は 100 ns から ms に変換する。ReadCount / WriteCount は内部に保持し、QueueDepth は瞬時値。SQL の iototaltime は上流の rq_ticks（重み付き時間）なので読み書きの累積時間の和で近似する。IdleTime を時刻から引いても要求の重なりは表せないため使用しない。上流の 2^32 補正に合わせて下位 32 ビットを使い、前回より小さいときは桁あふれを加算する。ピークは正の経過秒と非減少のセクタ数から計算し、出力後に上流どおりリセットする。初回のピーク・桁あふれは集計初期値 0。多重周回、カウンターのリセット、ディスク番号の再利用は区別できない。

ディスクごとに毎回 IOCTL を優先し、オープン失敗・取得失敗・不正値の場合に PDH に切り替える。PdhAddEnglishCounterW で PhysicalDisk(*) を指定し、PdhGetRawCounterArrayW で得た名前の先頭の十進数（例 `0 C:` の 0）を N と照合する。数字の直後は空白または末尾に限り、_Total は除外する。同じ番号が複数ある場合は最初の一致を採用する。選んだインスタンスについて同じクエリで以下を採取し、PdhGetRawCounterValue の型と状態を確認する。

| 英語カウンター | 生の FirstValue と変換 |
| --- | --- |
| Disk Read Bytes/sec、Disk Write Bytes/sec | PERF_COUNTER_BULK_COUNT の累積バイト数を 512 で割る |
| Disk Reads/sec、Disk Writes/sec | PERF_COUNTER_COUNTER の累積要求数を内部に保持する |
| Avg. Disk sec/Read、Avg. Disk sec/Write | PERF_AVERAGE_TIMER の要求数で割る前の累積時間。PdhGetCounterTimeBase の周波数 hz が正なら、x64 の 128 ビット積を使い floor(ticks × 10⁷ / hz) で 100 ns 単位に換算する。除算前に商のあふれを検査し、符号付き 64 ビットに収まる値を 10,000 で割って ms にする |
| Current Disk Queue Length | PERF_COUNTER_RAWCOUNT の瞬時値を ioqueue に使う |

[Microsoft の計算式](https://learn.microsoft.com/en-us/windows/win32/perfctrs/calculating-counter-values)と[時間基準の仕様](https://learn.microsoft.com/en-us/windows/win32/api/pdh/nf-pdh-pdhgetcountertimebase)に従い、整形済みの毎秒速や平均値は使わない。iototaltime は両方式とも読み書きの累積時間を合算してから ms にする。測定元をディスクごとに記録し、切り替わった標本を新しい基準値としてピークと桁あふれを 0 に戻す。

IOCTL の出力は DISK_PERFORMANCE のサイズから ERROR_INSUFFICIENT_BUFFER 時のみ倍増し、64 KiB で打ち切る。deviceDiag はオープンと取得を通じた accessDenied、invalidFunction、notSupported、missing（ファイルまたはパスなし）の件数と、その他の最後のエラーコード otherError（該当なしは 0）を記録する。diskperf の有効化が必要な環境もあるが、無効とドライバー非対応をエラーだけで断定できない。設定変更・昇格は行わない。

IOCTL はデバイス ACL やドライバーによって管理者権限を要する場合がある。PDH には PhysicalDisk カウンターの有効化と実行アカウントの読み取り権限（環境によって Performance Monitor Users 等）が必要。両方式で取得できない場合（型・時間基準の不一致や一部欠測を含む）は前回値を再掲せず測定列をすべて NULL にする。

Run 52746779417（windows-2022、PDH 追加前）は PASS だが、`windowsMetrics` は `measuredDevices=0`、`unavailableDevices=1` で、対象の測定列はすべて NULL。IOCTL の失敗原因は未確定。CPU は AuthenticAMD、論理 4、コア当たり 2 スレッド、ソケット当たり 2 コア、1 ソケット、2596 MHz。初回負荷は [0,0,0]、iowait は [null,null]。メモリ（kB）は free 13823960、cached 3370152、dirty 167236、swap 0、buffers null。walResolved と maintenanceEmpty はともに true。CI はキー対応、名称、非負値一式または全 NULL を検査し、制限環境も考慮して取得件数の下限は設けない。

Run 52747784262（windows-2022、PDH 追加後）も PASS だが、`measuredDevices=0`、`unavailableDevices=1` のままだった。失敗箇所は記録されておらず、10 MHz 固定条件、同一番号の重複、カウンター無効化のいずれが原因かは判定できない。上記の周波数換算と最初の一致の採用はこの実測後の変更で、取得件数の改善、桁あふれ、高負荷時の精度は Windows で未検証。

[PhysicalDisk の型](https://learn.microsoft.com/en-us/previous-versions/aa394308(v=vs.85))と [PdhGetRawCounterArrayW の仕様](https://learn.microsoft.com/en-us/windows/win32/api/pdh/nf-pdh-pdhgetrawcounterarrayw)を再確認した。初回はサイズ 0、バッファ NULL で PDH_MORE_DATA を期待し、返されたバイト数を確保する。

Run 52749164151 は PASS だが、`measuredDevices=0`、`deviceDiag={"ioctlOk":0,"pdhStage":"idle","pdhStatus":0,"instances":0,"counter":0}`。同一バックエンドで採取直後に確認しており、IOCTL 成功も PDH 試行もない。旧診断では列挙失敗と列挙成功時の物理ドライブ 0 件を区別できなかった。

dosDeviceError は QueryDosDeviceW の最終結果（成功時 0、失敗時 GetLastError）、deviceNames は列挙した名前の総数、physicalDrives はそのうち有効な PhysicalDriveN の数。失敗時は両件数とも 0 とし、補助探索の結果は件数に含めない。

staging の Summary は同一セッションで採取直後に一時関数を呼び、`windowsMetrics.deviceDiag` に補助探索を含む IOCTL 成功数 ioctlOk、最後の PDH 失敗（失敗なしなら最後の成功）の pdhStage、pdhStatus（符号なし、data では CStatus）、instances（_Total を含む配列件数）、counter（表の順に読み書きを分けて 1～7、対象外は 0）と上記 3 項目を残す。idle は PDH 未試行、wildcard は登録、discover は初回収集、match は番号照合、collect は個別カウンター登録後の収集、ok は成功。登録・収集時のエラーと照合・型・換算の失敗を区別できるが、アクセス制限と無効化の判別には環境確認が必要な場合がある。パスやインスタンス名は記録しない。

## 2. 負荷 — 試作

PdhAddEnglishCounterW で System の Processor Queue Length を読む。実行待ちスレッド数であり、実行中や割り込み不能待ちを含む Linux の負荷とは異なる。バックエンドの初回呼び出しでクエリと Windows スレッドプールタイマーを各 1 個作り、初回と最初の有効標本までは 3 列 NULL。初期化失敗時は次回呼び出しで再試行する。PDH の読み取り権限が必要。5 秒後から 5 秒ごとに取得し、初標本を 3 列の初期値にする。以後は前回値の重み exp(-5/60)、exp(-5/300)、exp(-5/900) で更新する。失敗時と最終成功から 15 秒以上経過時は一括 NULL、復帰時は再初期化する。実測 0 は有効。呼び出し時の代替測定は行わない。

コールバックは PostgreSQL API を呼ばず、InterlockedExchange で重複採取を避け、SRWLOCK で結果を共有する。通常終了時は on_proc_exit でタイマーを止め、実行中の処理を待ってからタイマーとクエリを解放する。PDH が停止すると終了待ちも延び得る。強制終了時は OS のプロセス回収に依存する。再接続すると履歴は消え、短命の接続では全欠測になり得る。

CI は同一接続で initialQueue の一括 NULL を検査し、loadStarted が真なら最大約 8 秒で loadTicks（失敗を含む完了回数）が正になることを確認する。load は非負 3 値または一括 NULL。初期化できない場合も区別して記録する。長時間の収束精度は未検証。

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

## 8. system_stats 先例適用後の実測（2026-12-30）

EnterpriseDB/system_stats v4.1 の Windows 実装を先例として、load average の 5 秒周期常時サンプリング（失敗・初回は 0 で偽装せず NULL）と PhysicalDrive0～32 の直接探索・IOCTL バッファ拡張・エラー分類を取り込んだ。メモリは先例が GlobalMemoryStatusEx のみで cached/dirty/buffers の先例はなく、現行の実測対応付けと buffers NULL を維持。iowait とログ保守も先例がなく NULL・空を維持。

Run 52754716733（windows-2022、HEAD c7c5f5b2）は PASS。`measuredDevices=1`、`unavailableDevices=0`、`deviceDiag.ioctlOk=2` で、デバイス I/O が初めて実測できた（QueryDosDevice は dosDeviceError=5 で失敗し、直接探索が効いた）。load は initialQueue が一括 NULL、loadStarted=true、loadTicks=1、load=[0,0,0]（実測 0）。メモリ（kB）は free 13991644、cached 4028292、dirty 185476、swap 0、buffers null。iowait は [null,null]、walResolved と maintenanceEmpty は true、snapshot 2 件・reporter 一致・cleanup 成功。
