# Second actual PGPORT Run: LocalService worker receipt and owned cleanup

Corrective overlay stacked exactly on #683
`42117de3559f9a2b78afea7fdcd2c5554b103b49`. Apply these files to the existing
complete **private-prep** candidate (current actual HEAD
`3a3d03a23db83df0132c53eca2004d1d6c5a9a25` before this overlay). The public
staging branch is not executable; no dispatch from it.

## Actual evidence and defect boundary

Muse verified host-intake Run 51808551945 / artifact 17857825772: nine exact
static local original receipts, each original deleted, no original uploaded or
executed, formal binding zero. This overlay leaves host intake unchanged.

PGPORT Run 51808556068 / artifact 17856718833: exact SDK16 same-run SHA
`0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`,
SDK original deleted, SDK stage failure null; real netsh and exclusive
loopback bind observations at 15432 outside 49152--65535 and reported exclusions.
The parent reached OWNED_LOCALSERVICE_PG after the existing eight-rule
egress checks, then WORKER_RECEIPT_REQUIRED line 120 and
HOLD_CLEANUP_INCOMPLETE. No successful owned pg_ctl start/stop or normal
cleanup is established. Do not infer that an unreported process never ran.

The actual gate at line 120 is missing terminal worker receipt or ongoing task
at the deadline; the prior readback does not distinguish scheduler launch,
worker operation, stop or timeout errors. The exact previous worker also had
an unprotected native stop inside finally before its only receipt write; a
stop exception can suppress that receipt. Its initialization/query were not
individually time-bounded while the scheduler could terminate the worker at
three minutes. These are concrete defects on the observed failure path, not
proof of the exact internal exception from the previous Run.

## Scoped operational change (no new admission validator)

- Execute only the previous successful diagnostic's actual task architecture:
  `python.exe -I -B` under the same Task Scheduler LocalService ServiceAccount
  / RunLevel Limited, with restricted child environment and exact reviewed
  #557 token.cs / attest.ps1 (also byte-identical to #555: Git blobs
  `1e367dc3e2bd97f1f4fabec902c6f1d75434ce1f`,
  `4b420270fa4e801cc5157009796637462c78b21a`). The former PS entry remains
  historical and is not invoked. The exact prior SID, non-elevated token,
  expected owned PostgreSQL image and creation time are witnessed.
- Preserve the same PG16 initdb semantics, 15432, only 127.0.0.1, existing
  actual pg_ctl start/stop, SQL loopback query and actual listener PID/path
  check, all existing netsh/bind/SDK/ACL/egress prerequisites. The listener
  still requires the actual owning process, matching PID, port and creation
  ticks. No alternate port, privileged fallback, or extra network access.
- Worker tools have individual deadlines and local logs only. Six-minute
  task budget accommodates the bounded stop path rather than cutting off
  finally at three minutes. Entry, progress and final metadata receipts are
  distinct. A failed ordinary operation or a failed stop cannot erase the
  final HOLD receipt; a mismatched PID file is never used to stop a different
  cluster. Parent retains actual TaskScheduler state/result and marker
  presence. If a worker genuinely cannot start/write, no fake final receipt
  is produced.
- Cleanup retains the existing owned task/rules/root/PID safeguards, also
  observes the exact four SDK processes of this Run (postgres, pg_ctl,
  initdb, psql) before removing containment and scratch. Any incomplete
  cleanup remains HOLD even if the worker otherwise observed PostgreSQL.
  Only actual successful worker start/query/listener/normal stop plus
  complete cleanup may produce the existing PGPORT pass status.

## Executed offline test

`test-pgport-worker-receipt.py` exercised 9/9 **memory-only synthetic** worker
state transitions: complete flow, launch failure, wrong token, init failure,
start error with own PID and normal stop, listener failure and stop, query
failure and stop, stop exception retaining terminal HOLD, wrong-PID file
never stopped. Python compile was checked; Windows, PowerShell, scheduler,
actual listener and executable behavior **not** run here.

```sh
python3 -B scripts/final-private-prep/test-pgport-worker-receipt.py \
  --worker scripts/final-private-prep/pgport-worker.py
```

The two reviewed token/helper sources are exact prior public source bytes;
no private logs, receipt contents, SDK archive, external GET or secret data
are included. The observed prior PGPORT netsh+bind remain 2/3; do not mark
the third complete without the next real worker readback and cleanup.
Host originals remain 9/9 static, diagnostic296/296, repair0, formal0/296.

Muse applies this PGPORT-only overlay plus the independently prepared
seq1 changes, recomputes the static source/recipe identities for the actual
new private HEAD, then dispatches `pgport-live-observe` once on
`candidate/final-296-v1` with that exact expected_commit and
`allow_pinned_get=true`. Formal collection, publication, signing, merge and
all execution are excluded from this PR.
