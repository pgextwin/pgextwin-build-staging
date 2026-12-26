import json
import re
from pathlib import Path

data = json.loads(Path(__file__).with_name("manifest.json").read_text())
rows = data["slots"]
assert [r["pg"] for r in rows] == list(range(15, 20))
assert (data["ready"], data["cliExecuted"], data["formalJudgments"]) == (5, 0, 0)
assert (data["run"], data["attempt"]) == (51971960730, 1)
repo, commit = data["repository"], data["commit"]
assert repo == "pgextwin/build-clean-candidate"
assert commit == "aadcc6230ae7fe091911a60e540c5bc1b0620034"
for key in ("job", "artifact", "zipSha256", "outerSha256"):
    assert len({r["verified"][key] for r in rows}) == 5
for row, version in zip(rows, ("15.20", "16.16", "17.12", "18.7", "19.0")):
    pg, v = row["pg"], row["verified"]
    assert v["job"] > 0 and v["artifact"] > 0 and v["zipBytes"] > 0
    assert v["testedVersion"] == version and v["buildMode"] == "normal"
    assert v["zip"] == f"plpgsql_check-v2.12.1-pg{pg}-windows-x64.zip"
    assert v["smoke"] == f"PASS: plpgsql_check PG{pg} functional smoke test"
    assert all(v[k] is True for k in ("checksumMatch", "metadataLogPass", "sbomLogPass"))
    for k in ("outer", "zip", "packageInfo", "spdx"):
        assert re.fullmatch("[a-f0-9]{64}", v[k + "Sha256"])
    assert row["capture"] == f"pg{pg}-651"
    assert row["missing"] == dict.fromkeys(
        "exitCode report installComparison retestDecision formalJudgment".split())
    assert row["command"] == (
        f"python3 verify-plpgsql-check-final-metadata.py --pg {pg} "
        f"--review-receipt receipt.json --zip {v['zip']} --zip-bytes {v['zipBytes']} "
        f"--zip-sha256 {v['zipSha256']} --packaging-repository {repo} "
        f"--build-repository {repo} --packaging-commit {commit} --build-commit {commit} "
        f"--tested-version {version} --run 51971960730 --attempt 1")
print("PASS 5/5 ready, 0/5 executed, 0/5 judged")
