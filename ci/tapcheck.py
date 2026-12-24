"""Validate the unchanged upstream SQL's flat TAP stream emitted by psql.
This is not pg_prove and does not claim an upstream pg_prove run.
"""
import re
def verify_tap(raw,planned):
    text=raw.decode("utf-8",errors="strict")
    lines=text.splitlines()
    plans=[];numbers=[];failed=[];skips=[];todos=[];bail=False;malformed=False;diag_plan_fail=False
    for line in lines:
        if line.startswith("Bail out!"):bail=True
        if line.startswith("# Looks like you "):diag_plan_fail=True
        if line.startswith("1.."):
            m=re.fullmatch(r"1\.\.([0-9]+)(?:\s+#.*)?",line)
            if not m or "#" in line:malformed=True
            else:plans.append(int(m.group(1)))
        elif line.startswith(("ok ","not ok ")):
            m=re.fullmatch(r"(not ok|ok)\s+([0-9]+)(?:\s+(.*))?",line)
            if not m:malformed=True;continue
            n=int(m.group(2));numbers.append(n);desc=m.group(3) or ""
            if m.group(1)=="not ok":failed.append(n)
            if re.search(r"(?:^|\s)#\s*SKIP\b",desc,re.I):skips.append(n)
            if re.search(r"(?:^|\s)#\s*TODO\b",desc,re.I):todos.append(n)
    complete=plans==[planned] and numbers==list(range(1,planned+1)) and not malformed
    passed=complete and not failed and not skips and not todos and not bail and not diag_plan_fail
    return {"plan":plans,"observedAssertions":len(numbers),"contiguousOrdinals":numbers==list(range(1,planned+1)),
            "failedAssertions":len(failed),"firstFailedOrdinals":failed[:5],"skipCount":len(skips),"todoCount":len(todos),
            "bailout":bail,"malformed":malformed,"planFailureDiagnostic":diag_plan_fail,
            "nonTapLines":len(lines)-len(numbers)-len(plans),"complete":complete,"pass":passed}
