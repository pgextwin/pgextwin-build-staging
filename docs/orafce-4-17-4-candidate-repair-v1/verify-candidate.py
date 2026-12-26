#!/usr/bin/env python3
"""Read-only local checks for the exact build #1052 transfer patch, not a CI gate."""
import argparse, hashlib, json, pathlib, re, subprocess, tempfile

OLD = "c03eefe5fcfe59c4a5b564676be3ffb33e191e5d"
NEW = "273288a02a6996882ff1b32b325241e9c85fc861"
HEAD = "383a6cb952c317272f5059d560e89ae1da8b1c9c"
TARGET = pathlib.Path("extensions/orafce/adapter.ps1")
BEFORE = "176a78a73b1d8e163b71ec4ac66499a54cd0da644229ed4e9a85d0765239fadd"
AFTER = "13f4f7cf1d180bea69f7db9dfe0f48bd7363a05b6563b9f6195849990621adf4"
LICENSE_BLOB = "ba1390db427562bc28f398f4e2adbc15e77069c9"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def hash256(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest()

def git(root, *args):
    return subprocess.run(["git", "--no-replace-objects", "-C", str(root), *args],
                          check=True, capture_output=True).stdout.decode().strip()

def read(root, rel):
    p = root / rel
    need(p.is_file() and not p.is_symlink(), "SOURCE_REGULAR_FILE_REQUIRED: " + str(rel))
    return p.read_bytes()

def pin(text, name):
    return re.search(r"\$script:Pinned" + name + r" = '([^']+)'", text)[1]

def listed(text, name):
    a = re.search(r"\$script:" + name + r" = @\(\n([\s\S]*?)\n\)", text)[1]
    return re.findall(r"'([A-Za-z0-9_]+)'", a)

def source_audit(root, version, commit, adapter, canonical_license):
    need(git(root, "rev-parse", "HEAD") == commit, "WRONG_SOURCE_COMMIT")
    git(root, "diff", "--quiet", "HEAD", "--")
    c_paths = sorted(root.glob("*.c"))
    sql_paths = sorted(root.glob("orafce--*.sql"))
    need(len(c_paths) == 31 and len(sql_paths) == 42, "SOURCE_FILE_COUNT")
    c = [x for p in c_paths for x in re.findall(r"PG_FUNCTION_INFO_V1\(\s*([A-Za-z0-9_]+)\s*\)",
                                                 read(root, p.name).decode())]
    audit = listed(adapter, "AuditedFunctions")
    need(len(c) == len(set(c)) == len(audit) == len(set(audit)) == 257 and set(c) == set(audit), "C_EXPORT_AUDIT")
    sql = set()
    for p in sql_paths:
        s = read(root, p.name).decode()
        sql.update(re.findall(r"AS\s+'MODULE_PATHNAME'\s*,\s*'([A-Za-z_][A-Za-z0-9_]*)'", s, re.I))
        sql.update(re.findall(r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+(?:[A-Za-z_][A-Za-z0-9_]*\.)?([A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*?\bAS\s+'MODULE_PATHNAME'(?!\s*,)", s, re.I | re.S))
    need(len(sql) == 254 and sql <= set(c) and set(c)-sql == set(listed(adapter, "AuditedNonSqlFunctions")), "SQL_C_AUDIT")
    need("orafce--4.17.sql" in {p.name for p in sql_paths}, "INSTALL_SQL")
    control = read(root, "orafce.control").decode()
    need(re.search(r"(?m)^\s*default_version\s*=\s*'4\.17'\s*$", control), "SQL_DEFAULT_VERSION")
    magic = read(root, "magic.c").decode()
    need("PG_MODULE_MAGIC_EXT" in magic and '"orafce"' in magic and ('"' + version + '"') in magic
         and re.search(r"#elif\s+defined\s+PG_MODULE_MAGIC", magic) and "PG_MODULE_MAGIC;" in magic, "MODULE_MAGIC")
    need(re.search(r"void\s+_PG_init\s*\(", read(root, "orafce.c").decode()), "MODULE_INIT")
    meson = read(root, "meson.build").decode().splitlines()
    need(sum(bool(re.match(r"^\s*module_lib\s*=\s*shared_module\s*\(\s*$", x)) for x in meson) == 1
         and meson.count("  dependencies: postgres_lib,") == 1 and not any("vs_module_defs" in x for x in meson),
         "MESON_ANCHORS")
    builtins = re.findall(r"PGDLLEXPORT\s+Datum\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", read(root, "builtins.h").decode())
    need(len(builtins) == len(set(builtins)) == 257 and set(builtins) == set(c), "BUILTINS_EXPORT_DECLARATIONS")
    license = read(root, "LICENSE")
    need(len(license) == 713 and blob(license) == LICENSE_BLOB and license == canonical_license
         and license == read(root, "COPYRIGHT.orafce"), "CANONICAL_LICENSE")
    return ({p.name for p in c_paths}, {p.name for p in sql_paths}, set(c), sql)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--candidate-root", required=True, type=pathlib.Path)
    p.add_argument("--old-source", type=pathlib.Path)
    p.add_argument("--new-source", type=pathlib.Path)
    a = p.parse_args()
    need(bool(a.old_source) == bool(a.new_source), "BOTH_LOCAL_SOURCE_CHECKOUTS_REQUIRED")
    need(git(a.candidate_root, "rev-parse", "HEAD") == HEAD, "EXACT_1052_CANDIDATE_REQUIRED")
    before = read(a.candidate_root, TARGET)
    need(hash256(before) == BEFORE and len(before) == 29975, "EXACT_ADAPTER_PREIMAGE_REQUIRED")
    manifest = json.loads(read(a.candidate_root, TARGET.parent / "extension.json"))
    need(manifest["upstream"] == {"repository":"orafce/orafce","ref":"VERSION_4_17_4","version":"4.17.4","commit":NEW}
         and manifest["packaging"]["sqlVersion"] == "4.17"
         and manifest["postgresql"]["majors"] == [15,16,17,18,19], "CANDIDATE_MANIFEST")
    text = before.decode()
    need(pin(text, "UpstreamRef") == "VERSION_4_17_3" and pin(text,"UpstreamVersion") == "4.17.3"
         and pin(text,"UpstreamCommit") == OLD, "OLD_GUARD_FAILURE_NOT_REPRODUCED")
    patch = pathlib.Path(__file__).with_name("adapter.patch").read_bytes()
    with tempfile.TemporaryDirectory(prefix="orafce1052-patch-test-") as td:
        root = pathlib.Path(td)
        f = root / TARGET
        f.parent.mkdir(parents=True)
        f.write_bytes(before)
        for flags in (["--check"], []):
            subprocess.run(["git", "apply", *flags, "-"], cwd=root, input=patch, check=True, capture_output=True)
        after = f.read_bytes()
    need(hash256(after) == AFTER and len(after) == 29975, "EXACT_ADAPTER_POSTIMAGE")
    new = after.decode()
    need(pin(new,"UpstreamRef") == manifest["upstream"]["ref"] and pin(new,"UpstreamVersion") == manifest["upstream"]["version"]
         and pin(new,"UpstreamCommit") == manifest["upstream"]["commit"], "EXACT_NEW_SOURCE_PIN")
    need(r'''if ($magicContent -notmatch '"4\.17\.4"')''' in new, "EXACT_NEW_MAGIC_GUARD")
    reverse = new.replace("VERSION_4_17_4","VERSION_4_17_3").replace("4.17.4","4.17.3").replace(r"4\.17\.4",r"4\.17\.3").replace(NEW,OLD)
    need(reverse == text and len(text.splitlines()) == len(new.splitlines())
         and sum(u != v for u,v in zip(text.splitlines(),new.splitlines())) == 8, "EXACT_EIGHT_CHANGED_LINES")
    license = read(a.candidate_root, TARGET.parent / "licenses/LICENSE")
    need(len(license) == 713 and blob(license) == LICENSE_BLOB, "PACKAGING_LICENSE_UNCHANGED")
    print("PASS candidate manifest, exact patch pre/post bytes, git apply --check and apply in temporary folder, eight-line delta, exact reverse, canonical license")
    if a.old_source:
        old = source_audit(a.old_source,"4.17.3",OLD,text,license)
        current = source_audit(a.new_source,"4.17.4",NEW,new,license)
        need(old == current, "EXACT_OLD_NEW_SOURCE_EXPORT_ROSTERS")
        print("PASS both pinned local source audits: 31 C, 42 SQL, 257 C / 254 SQL symbols, canonical license and existing control/Meson anchors")
    else:
        print("LOCAL_SOURCE_REPEAT_NOT_REQUESTED")
    print("NO_WINDOWS_BUILD_NO_CI_NO_FORMAL_BINDING")
if __name__ == "__main__":
    main()
