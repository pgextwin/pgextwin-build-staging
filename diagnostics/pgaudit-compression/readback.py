#!/usr/bin/env python3
"""A standalone synthetic ABI readback. It never launches PostgreSQL."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import struct
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "source-pins.json").read_text())
NAMES = ("zlib", "lz4", "zstd")
TOOL = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS="1")

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def command(*args, cwd=None, quiet=False):
    args = [str(x) for x in args]
    print("+", subprocess.list2cmdline(args), flush=True)
    r = subprocess.run(args, cwd=cwd, env=TOOL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, check=False)
    output = r.stdout.decode("utf-8", errors="replace")
    if not quiet or r.returncode:
        print(output, flush=True)
    require(r.returncode == 0, f"{args[0]} exit code {r.returncode}")
    return output.strip()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def safe_unpack(archive, dest, ignored_symlinks=()):
    with zipfile.ZipFile(archive) as z:
        seen = set()
        omitted = set()
        for info in z.infolist():
            path = PurePosixPath(info.filename)
            require(path.parts and not path.is_absolute() and not any(
                p == ".." or ":" in p or "\\" in p or p.endswith((" ", ".")) for p in path.parts
            ), f"invalid source path: {info.filename}")
            s = path.as_posix().casefold()
            require(s not in seen, f"source alias: {info.filename}")
            seen.add(s)
            if stat.S_ISLNK(info.external_attr >> 16):
                require(info.filename in ignored_symlinks and z.read(info) == b"zstd",
                        f"unexpected source symlink: {info.filename}")
                omitted.add(info.filename)
                continue  # fixed unbuilt CLI-test aliases; never extract links
            out = dest.joinpath(*path.parts)
            if info.is_dir():
                out.mkdir(parents=True, exist_ok=True)
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, out.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
        require(omitted == set(ignored_symlinks), "the pinned unused test links changed")
    return sorted(omitted)

def verified_sources(root, local=None):
    root.mkdir(parents=True)
    out = {}
    for name in NAMES:
        p = PINS[name]
        rev = p["tagResolvedCommit"]
        if local is None:
            repo = root / (name + ".git")
            command("git", "init", "--bare", repo)
            command("git", "-C", repo, "-c", "credential.helper=", "fetch",
                    "--depth=1", "--no-tags", p["repositoryURL"] + ".git", rev)
            require(command("git", "-C", repo, "rev-parse", "FETCH_HEAD", quiet=True) == rev,
                    f"{name}: fetched rev mismatch")
        else:
            repo = local / name
            require(command("git", "-C", repo, "rev-parse", "HEAD", quiet=True) == rev,
                    f"{name}: local ref mismatch")
        tree = command("git", "-C", repo, "rev-parse", rev + "^{tree}", quiet=True)
        require(tree == p["tree"], f"{name}: tree mismatch")
        archive = root / (name + ".zip")
        command("git", "-C", repo, "archive", "--format=zip", "--output=" + str(archive), rev)
        dest = root / name
        dest.mkdir()
        unused = ("tests/cli-tests/bin/unzstd", "tests/cli-tests/bin/zstdcat") if name == "zstd" else ()
        omitted = safe_unpack(archive, dest, unused)
        for rel, pin in p["observedFixedFileBlobs"].items():
            contents = (dest / rel).read_bytes()
            require(len(contents) == pin["bytes"] and sha(contents) == pin["sha256"],
                    f"{name}: pinned bytes changed at {rel}")
        for notice in p["noticeByteReadback"]:
            original = (dest / notice["sourcePath"]).read_bytes()
            a, b = map(int, notice["sourceByteRange"].split(":"))
            require(0 <= a < b <= len(original) and sha(original[a:b]) == notice["sha256"] and
                    b - a == notice["bytes"], f"{name}: notice mismatch {notice['sourcePath']}")
        out[name] = dict(commit=rev, tree=tree, sourceFiles=len(p["observedFixedFileBlobs"]),
                         noticeCount=len(p["noticeByteReadback"]), skippedUnbuiltTestSymlinks=omitted)
    return out

def pe_read(data):
    def take(off, fmt):
        require(0 <= off and off + struct.calcsize(fmt) <= len(data), "truncated PE")
        return struct.unpack_from(fmt, data, off)
    require(data.startswith(b"MZ"), "not an MZ executable")
    pe, = take(60, "<I")
    require(data[pe:pe+4] == b"PE\0\0", "missing PE signature")
    mach, sections = take(pe+4, "<HH")
    opt_size, = take(pe+20, "<H")
    opt = pe+24
    magic, = take(opt, "<H")
    require(mach == 0x8664 and magic == 0x20b and opt_size >= 112, "not x64 PE32+")
    base, = take(opt+24, "<Q")
    directories, = take(opt+108, "<I")
    require(directories <= (opt_size-112)//8, "invalid PE directory count")
    spans = []
    for n in range(sections):
        size, va, raw_size, raw = take(opt+opt_size+40*n+8, "<IIII")
        spans.append((va, min(size, raw_size), raw))
    def rva(value):
        for start, size, raw in spans:
            if start <= value < start + size:
                return raw + value - start
        raise RuntimeError("unmapped PE RVA")
    def table(idx, width):
        if idx >= directories:
            return []
        va, size = take(opt+112+idx*8, "<II")
        if not va:
            require(not size, "invalid empty PE import table")
            return []
        import_names = []
        for i in range(size//width):
            fields = take(rva(va+i*width), "<" + str(width//4) + "I")
            if not any(fields):
                return sorted(set(import_names))
            addr = fields[3] if idx == 1 else fields[1]
            if idx == 13 and not fields[0] & 1:
                addr -= base
            start = rva(addr)
            end = data.find(b"\0", start, start+256)
            require(end > start, "invalid PE import name")
            import_names.append(data[start:end].decode("ascii").lower())
        raise RuntimeError("unterminated PE import table")
    return table(1, 20), table(13, 32)

def audit_compile_commands(build, sources):
    items = json.loads((build / "compile_commands.json").read_text())
    counts = {n: 0 for n in (*NAMES, "probe")}
    roots = {name: (sources/name).resolve() for name in NAMES}
    for entry in items:
        p = Path(entry["file"]).resolve()
        lane = next((n for n,r in roots.items() if p.is_relative_to(r)),
                    "probe" if p == HERE/"compression-probe.c" else None)
        if not lane:
            continue
        cmd = entry.get("command", " ".join(entry.get("arguments", [])))
        require(re.search(r"(^|\s)[/-]MD(\s|$)", cmd) and
                not re.search(r"(^|\s)[/-](?:MT[dD]?|MD[dD])(\s|$)", cmd),
                f"unproved compiler runtime for {p.name}")
        counts[lane] += 1
    require(all(counts.values()), f"missing compile commands: {counts}")
    return counts

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True, type=Path)
    ap.add_argument("--source-only-local", type=Path)
    args = ap.parse_args()
    scratch = args.scratch.resolve()
    local = args.source_only_local.resolve() if args.source_only_local else None
    require(local or (sys.platform == "win32" and os.environ.get("RUNNER_ARCH") == "X64"),
            "native Windows x64 required; no Windows evidence generated")
    scratch.mkdir()
    source_path = scratch / "sources"
    pins = verified_sources(source_path, local)
    if local:
        print(json.dumps({"sourceOnly": True, "pins": pins, "windowsPassed": False}, sort_keys=True))
        return
    for tool in ("cmake", "ninja", "cl"):
        require(shutil.which(tool), f"missing {tool}")
    versions = {tool: command(tool, "--version").splitlines()[0] for tool in ("cmake", "ninja")}
    build = scratch/"build"
    command("cmake", "-S", HERE, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
            "-DPGEXTWIN_SOURCES=" + str(source_path), "-DCMAKE_C_COMPILER=cl")
    command("cmake", "--build", build, "--target", "compression-probe", "--parallel", "2", "--verbose")
    files = [Path(p).resolve() for p in (build/"diagnostic-files.txt").read_text().splitlines()]
    require(len(files)==4 and all(p.is_relative_to(build.resolve()) for p in files), "unexpected link outputs")
    exe, *libs = files
    compiled = audit_compile_commands(build, source_path)
    normal, delay = pe_read(exe.read_bytes())
    allow = re.compile(r"^(kernel32|kernelbase|ntdll|ucrtbase|vcruntime140(?:_1)?|api-ms-win-(?:crt|core)-[a-z0-9-]+)\.dll$")
    require("kernel32.dll" in normal and all(allow.fullmatch(d) for d in normal+delay) and
            any(d == "ucrtbase.dll" or d.startswith("api-ms-win-crt-") for d in normal+delay),
            f"unexpected imported DLLs: {normal + delay}")
    require(all(lib.suffix.lower()==".lib" and lib.read_bytes().startswith(b"!<arch>\n") for lib in libs),
            "invalid static library")
    linkmap = (build/"probe.map").read_bytes()
    require(all(lib.stem.lower().encode() in linkmap.lower() for lib in libs), "one or more static archive names missing from link map")
    result = command(exe)
    for marker in ("zlib 1.4 gzip", "LZ4 1.11.1 frame", "Zstandard 1.6.0 custom-allocation"):
        require(any(line.startswith(marker) and line.endswith(" PASS") for line in result.splitlines()),
                f"functional probe missing version and success marker {marker}")
    evidence = dict(scope="compression-dependencies-only", windowsX64StaticRoundTrips=3,
                    candidate=os.environ.get("GITHUB_SHA"), run=os.environ.get("GITHUB_RUN_ID"),
                    attempt=os.environ.get("GITHUB_RUN_ATTEMPT"), image=os.environ.get("ImageVersion"),
                    versions=versions, verifiedSources=pins, compileCounts=compiled, CRT="/MD",
                    archives={p.name:sha(p.read_bytes()) for p in libs},
                    executableSHA256=sha(exe.read_bytes()), linkMapSHA256=sha(linkmap),
                    importNormal=normal, importDelay=delay, postgresLoaded=False, releaseAuthorized=False)
    print("PGEXTWIN_SYNTHETIC_DIAGNOSTIC " + json.dumps(evidence, sort_keys=True))
if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError) as e:
        print(f"DENIED: {e}", file=sys.stderr)
        sys.exit(2)
