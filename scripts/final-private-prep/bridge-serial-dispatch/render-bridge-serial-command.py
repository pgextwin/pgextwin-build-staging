#!/usr/bin/env python3
"""Render an existing private bridge operation command. Never execute any command."""
import argparse
import json
import pathlib
import shlex
import sys

BASE=pathlib.Path(__file__).resolve().parent

def rows(name,base=BASE):
    with (base/name).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def select(items,key,value):
    result=[r for r in items if r[key]==value]
    if len(result)!=1:raise ValueError("choose one exact packet row")
    return result[0]

def command(row_kind,key,phase,base=BASE):
    if row_kind=="edge":
        row=select(rows("edges.jsonl",base),"edge",key)
        op=select(rows("runtime-operations.jsonl",base),"operationId",row["sharedOperation"])
        if phase=="describe":return {"edge":row,"operation":op}
        if not row["dispatchThisRow"]:
            raise ValueError("shared witness: use owner edge "+row["dispatchOwnerEdge"])
        if phase not in op["commands"] or "argv" not in op["commands"][phase]:
            raise ValueError("choose existing phase for this row")
        return op["commands"][phase]
    row=select(rows("producer-operations.jsonl",base),"producer",key)
    if phase=="describe":return row
    if phase=="probe":return {"argv":row["probe"]["argv"]}
    if phase not in row["rebuildCommands"]:raise ValueError("choose existing producer phase")
    return row["rebuildCommands"][phase]

def required(template):
    if isinstance(template,dict):
        if "bind" in template:return {template["bind"]}
        return set().union(*(required(v) for v in template.values()))
    if isinstance(template,list):return set().union(*(required(v) for v in template))
    return set()

def bind(template,values):
    if isinstance(template,dict):
        if "bind" in template:
            value=values[template["bind"]]
            if not isinstance(value,str) or not value:raise ValueError("binding must be an actual nonempty string: "+template["bind"])
            suffix=template.get("suffix")
            return value.rstrip("/\\")+suffix if suffix else value
        return {k:bind(v,values) for k,v in template.items()}
    if isinstance(template,list):return [bind(v,values) for v in template]
    return template

def as_shell(resolved):
    result=shlex.join(resolved["argv"])
    if "stdinFile" in resolved:result+=" < "+shlex.quote(resolved["stdinFile"])
    return result

def main():
    a=argparse.ArgumentParser(description=__doc__)
    g=a.add_mutually_exclusive_group(required=True);g.add_argument("--edge");g.add_argument("--producer")
    a.add_argument("--phase",required=True,choices=("describe","probe","source","prepare-provider","rollover","frame","pack","dispatch"))
    a.add_argument("--bindings",type=pathlib.Path);a.add_argument("--format",choices=("json","shell","bindings"),default="shell")
    p=a.parse_args();kind,key=("edge",p.edge) if p.edge is not None else ("producer",p.producer)
    try:
        template=command(kind,key,p.phase)
        if p.phase=="describe":print(json.dumps(template,ensure_ascii=False,indent=2));return 0
        names=required(template)
        if p.format=="bindings":print(json.dumps(sorted(names)));return 0
        if p.bindings is None:raise ValueError("required actual bindings: "+", ".join(sorted(names)))
        values=json.loads(p.bindings.read_text(encoding="utf-8"))
        if names-set(values):raise ValueError("missing actual bindings: "+", ".join(sorted(names-set(values))))
        result=bind(template,values)
        # This prints the existing operation only.  No subprocess, gh, approval
        # creation, network, repo change or dispatch. Muse executes deliberately.
        print(json.dumps(result,ensure_ascii=False) if p.format=="json" else as_shell(result))
        return 0
    except (ValueError,KeyError) as exc:
        print(str(exc),file=sys.stderr)
        return 2
if __name__=="__main__":sys.exit(main())
