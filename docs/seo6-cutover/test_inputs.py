"""Offline only. With a private bindings file, write package files locally."""
import hashlib
import json
from pathlib import Path
import re
import sys
if not __debug__:
    raise RuntimeError("Run without -O")

raw = Path(__file__).with_name("inputs.json").read_bytes()
data = json.loads(raw)
channels = data["channels"]
slots = set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", raw.decode()))
assert slots == set(data["bindings"]) and len(slots) == 10
assert raw.count(b"{{") == sum(raw.count(("{{"+k+"}}").encode()) for k in slots)
assert set(channels) == {"search","bing","winget","scoop","awesome","analytics"}
assert all(c["owner"] is True for c in channels.values())
for key in ("search","bing"):
    assert channels[key]["sitemap"] == channels[key]["property"] + "sitemap.xml"
files = channels["winget"]["files"]
assert {v["ManifestType"] for v in files.values()} == {"version","installer","defaultLocale"}
installer = files["pgextwin.pgextwin.installer.yaml"]["Installers"][0]
scoop = channels["scoop"]["manifest"]["architecture"]["64bit"]
assert installer["InstallerUrl"] == scoop["url"] == "{{EXE}}"
assert installer["InstallerSha256"] == scoop["hash"] == "{{SHA256}}"
assert not re.search(rb'https?://|G-[A-Z0-9]{5,}|gh[pousr]_|github_pat_|AIza|PRIVATE KEY|[a-fA-F0-9]{32,}|password|secret|token', raw, re.I)
# Pin the reviewed empty template, including all free-text fields.
assert hashlib.sha256(raw).hexdigest() == "f1319925ebd8461c62d703cdaf8929f2a27686a2acdb2e02f492538ffc12958f"
print("6/6 templates, 10 distinct slots,",raw.count(b"{{"),"uses, no live credentials")
if len(sys.argv) == 1:
    sys.exit()
import yaml
src, dest = sys.argv[1:]
b = json.loads(Path(src).read_text(encoding="utf8"))
assert set(b) == slots and all(isinstance(x,str) for x in b.values())
ids = [b[k+"_ID"] for k in ("BUILD","CATALOG")]
assert all(re.fullmatch("[1-9][0-9]*", x) for x in ids)
assert len(set(ids)) == 2 and not set(ids).intersection({"1405931353","1405939279","1512723678","1512723737"})
for name in ("BUILD","CATALOG"):
    assert b[name+"_URL"] == "https://github.com/pgextwin/"+name.lower()
assert re.fullmatch(r"https://[A-Za-z0-9.-]+/(?:[\w.-]+/)*", b["SITE"])
assert re.fullmatch(r"1\.0(?:\.[0-9]+)*", b["VERSION"])
assert re.fullmatch("[a-f0-9]{64}", b["SHA256"])
assert re.fullmatch("[A-Za-z0-9.+-]+", b["LICENSE"])
assert re.fullmatch("G-[A-Z0-9]+", b["GA_ID"])
assert b["EXE"] == b["CATALOG_URL"]+"/releases/download/cli-v"+b["VERSION"]+"/pgextwin.exe"
content = raw.decode()
for k,v in b.items():
    content = content.replace("{{"+k+"}}",v)
assert "{{" not in content
out = Path(dest)
out.mkdir(parents=True,exist_ok=False)
(out/"resolved.json").write_text(content,encoding="utf8")
c = json.loads(content)["channels"]
for name,obj in c["winget"]["files"].items():
    if "Installers" in obj:
        obj["Installers"][0]["InstallerSha256"] = b["SHA256"].upper()
    path = out/c["winget"]["directory"]/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(yaml.safe_dump(obj,sort_keys=False),encoding="utf8")
path = out/c["scoop"]["path"]
path.parent.mkdir()
path.write_text(json.dumps(c["scoop"]["manifest"],indent=4)+"\n",encoding="utf8")
