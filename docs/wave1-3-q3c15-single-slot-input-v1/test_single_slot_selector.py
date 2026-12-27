"""Static exact-source and scope fixture check; does not run PowerShell or CI."""
import hashlib
import json
from pathlib import Path
import argparse


def blob(text):
    raw=text.encode("utf-8")
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def check_source(current, expected_blob):
    param = '    [string]$EffectiveDate,\n\n    [Parameter(Mandatory = $false)]\n    [int]$SelectedPostgreSqlMajor = 0\n)'
    prior = '    [string]$EffectiveDate\n)'
    start = '# Manual producer requests may select one already resolved, eligible PG row.'
    end = '$matrix = @{ include = $matrixEntries } | ConvertTo-Json -Compress -Depth 10'
    assert current.count(param)==1 and current.count(start)==1 and current.count(end)==1
    at=current.index(start); finish=current.index(end)
    inserted=current[at:finish]
    assert '$SelectedPostgreSqlMajor -ne 0' in inserted
    assert 'Where-Object { [int]$_.major -eq $SelectedPostgreSqlMajor }' in inserted
    assert '$selectedEntries.Count -ne 1' in inserted
    assert '$matrixEntries = $selectedEntries' in inserted
    restored=(current[:at]+current[finish:]).replace(param,prior,1)
    assert blob(restored)==expected_blob
    return restored


def select_fixture(rows, major):
    if major==0: return rows
    chosen=[r for r in rows if r["major"]==major]
    if len(chosen)!=1: raise ValueError("single eligible row")
    return chosen


def check_ticket(direct, source):
    row=next(r for r in source["slots"] if r["slot"]=="q3c|15")
    assert direct["repository"]==source["producer"]
    assert direct["observedCleanCommit"]==source["commit"]
    assert direct["observedWorkflowBlob"]==source["sharedBlobs"][direct["workflowPath"]]
    assert direct["observedResolverBlob"]==source["sharedBlobs"]["scripts/resolve-matrix.ps1"]
    assert direct["slot"]==row["slot"] and direct["tested"]==row["tested"]
    assert direct["source"]==source["recipes"]["q3c"]["source"]
    assert direct["license"]==source["recipes"]["q3c"]["license"]
    for k in ("artifact","zip","sidecar","sbom"): assert direct["expected"][k]==row[k]
    assert direct["requiredWorkflowInput"]=={"extension":"q3c","postgresql_major":15}
    assert direct["actualRun"] is None and not direct["dispatchExecuted"]
    rows=[{"major":r["pg"],"source":source["recipes"]["q3c"]["source"],"recipe":r["key"]}
          for r in source["slots"] if r["recipe"]=="q3c"]
    assert len(rows)==5 and select_fixture(rows,0)==rows
    assert select_fixture(rows,15)==[rows[0]]
    for bad_rows, major in ((rows,14),(rows+[rows[0]],15)):
        try: select_fixture(bad_rows,major)
        except ValueError: pass
        else: raise AssertionError("unsafe non-single fixture")
    return len(rows)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--resolver",required=True,type=Path)
    p.add_argument("--next16-manifest",required=True,type=Path)
    p.add_argument("--ticket",required=True,type=Path)
    a=p.parse_args()
    d=json.loads(a.ticket.read_text())
    source=json.loads(a.next16_manifest.read_text())
    check_source(a.resolver.read_text(),d["observedResolverBlob"])
    print("exact restored preimage, one-row scope fixture:",check_ticket(d,source))


if __name__=="__main__":
    main()
