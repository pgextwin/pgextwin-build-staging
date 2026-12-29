import argparse
import hashlib
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent

def verify(root, upstream_license, package=None):
    pins = json.loads((root / "static-license-input.json").read_bytes())
    template = json.loads((root / "extension.template.json").read_bytes())
    expected = {"LICENSE", "THIRD-PARTY-NOTICES.md"}
    records = pins["references"]
    if len(records) != 2 or {r["name"] for r in records} != expected:
        raise ValueError("Reference roster mismatch")
    if not pins["candidateOnly"] or pins["formalPackageReady"] or pins["fullTransitiveNoticeClosure"]:
        raise ValueError("Candidate notice must not claim formal closure")
    refs = {}
    for r in records:
        ref = root / "licenses" / r["name"]
        if ref.is_symlink():
            raise ValueError("Reference symlink")
        raw = ref.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if (len(raw), hashlib.sha256(raw).hexdigest(), blob) != (r["bytes"], r["sha256"], r["gitBlob"]):
            raise ValueError("Static reference mismatch: " + r["name"])
        refs[r["name"]] = raw
    if upstream_license.read_bytes() != refs["LICENSE"]:
        raise ValueError("Upstream LICENSE mismatch")
    rows = template["license"]["files"]
    if len(rows) != 2 or {r["repositoryPath"] for r in rows} != {"licenses/" + n for n in expected}:
        raise ValueError("Template references mismatch")
    notice = next(r for r in rows if r["repositoryPath"].endswith("NOTICES.md"))
    if notice["sha256"] != hashlib.sha256(refs["THIRD-PARTY-NOTICES.md"]).hexdigest():
        raise ValueError("Template notice pin mismatch")
    if package is not None:
        with zipfile.ZipFile(package) as z:
            for name, ref in refs.items():
                matches = [e for e in z.infolist() if e.filename == name]
                if len(matches) != 1 or matches[0].file_size != len(ref) or z.read(matches[0]) != ref:
                    raise ValueError("Candidate ZIP reference mismatch: " + name)
    return {"candidateOnly": True, "staticReferenceChecks": 2, "zipReferenceChecks": 2 if package else 0, "fullTransitiveNoticeClosure": False, "formalPackageReady": False}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--upstream-license", type=Path, required=True)
    p.add_argument("--package", type=Path)
    args = p.parse_args()
    print(json.dumps(verify(HERE, args.upstream_license, args.package)))
