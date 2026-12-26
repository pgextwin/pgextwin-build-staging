import hashlib
import json
import re
from collections import Counter
from pathlib import Path

raw = Path(__file__).with_name("determination.json").read_bytes()
data = json.loads(raw)
rows = data["slots"]
assert len(rows) == len(set(data["planNotice"])) == 83
assert [r["slot"] for r in rows] == data["planNotice"]
assert len({r["ordinal"] for r in rows}) == 83
assert sum(r["ordinal"] <= 45 for r in rows) == 22
assert Counter(r["holdClass"] for r in rows) == {"NO_FROZEN_RECEIPT": 77, "DIAGNOSTIC_ONLY": 6}
assert [sum(r[k] for r in rows) for k in ("delta", "unchanged")] == [163, 234]
diagnostics = {"pg_cron|16"} | {f"orafce|{pg}" for pg in range(15, 20)}
for row in rows:
    diag = row["slot"] in diagnostics
    assert diag == bool(row["diagnosticRun"]) == (row["holdClass"] == "DIAGNOSTIC_ONLY")
    assert row["diagnosticReceiptAndApproval"] == ("present" if diag else "missing")
    assert row["componentSpdx"] == row["componentMatch"] == row["selectedNoticeText"] == "present"
    assert row["formalProducerReceipt"] == row["productionFinalNoticeProof"] == row["formalApprovalEnvelope"] == "missing"
    assert row["offlineClosable"] is False
    for key in ("recipeSha256", "componentZipSha256", "spdxSha256"):
        assert re.fullmatch("[0-9a-f]{64}", row[key])
assert hashlib.sha256(raw).hexdigest() == "af2ff84b1f36330acbceba4e30218a0a48b3a467a3091935010b657470189f23"
print("PASS 83 classified, 0 offline, 83 blocked")
