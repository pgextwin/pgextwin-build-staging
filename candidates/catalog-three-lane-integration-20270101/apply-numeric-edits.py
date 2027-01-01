"""Render only existing source-number replacements into a separate output directory."""
import argparse, hashlib, json, re
from pathlib import Path

def apply_plan(root, plan, stage):
    output={}
    for path, rows in plan["stages"][stage]["fileEdits"].items():
        source=(root/path).read_text(encoding="utf-8")
        lines=source.splitlines(keepends=True)
        for row in rows:
            found=[i for i,line in enumerate(lines) if hashlib.sha256(line.encode()).hexdigest()==row["preimageLineSha256"]]
            if len(found)!=1:
                raise ValueError(f"Exact numeric source line unavailable: {path}:{row['observedLine']}")
            idx=found[0]; line=lines[idx]
            for change in sorted(row["tokenEdits"], key=lambda c:c["start"], reverse=True):
                start,end=change["start"],change["end"]
                if line[start:end]!=change["before"]:
                    raise ValueError(f"Numeric token preimage differs: {path}:{idx+1}")
                line=line[:start]+change["after"]+line[end:]
            if hashlib.sha256(line.encode()).hexdigest()!=row["postimageLineSha256"]:
                raise ValueError(f"Numeric postimage differs: {path}:{idx+1}")
            lines[idx]=line
        output[path]="".join(lines)
    return output

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--plan",type=Path,default=Path(__file__).with_name("numeric-edits.json"))
    p.add_argument("--stage",choices=["semver","pgsodium","wrappers"],required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    root=a.catalog.resolve();out=a.output.resolve()
    if out.exists() or root==out or root in out.parents:
        p.error("Use a new output directory outside the checkout")
    plan=json.loads(a.plan.read_text(encoding="utf-8"))
    files=apply_plan(root,plan,a.stage)
    out.mkdir()
    for path,source in files.items():
        t=out/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(source,encoding="utf-8",newline="\n")
    print(json.dumps({"candidateOnly":True,"stage":a.stage,"files":sorted(files),"productionApplied":False}))
if __name__=="__main__":
    main()
