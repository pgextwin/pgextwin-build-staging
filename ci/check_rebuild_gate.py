"""Verify rebuilt dist/*.zip inner roster count and AMD64 PE DLL export count."""
import argparse
import glob
import hashlib
import struct
import zipfile


def pe_export_count(data: bytes) -> int:
    assert len(data) > 64 and data[:2] == b"MZ", "Missing DOS header"
    pe = struct.unpack_from("<I", data, 60)[0]
    assert data[pe:pe + 4] == b"PE\0\0", "Missing PE signature"
    machine = struct.unpack_from("<H", data, pe + 4)[0]
    num_sec = struct.unpack_from("<H", data, pe + 6)[0]
    opt_sz = struct.unpack_from("<H", data, pe + 20)[0]
    charac = struct.unpack_from("<H", data, pe + 22)[0]
    opt_off = pe + 24
    magic = struct.unpack_from("<H", data, opt_off)[0]
    assert machine == 0x8664 and magic == 0x20B and (charac & 0x2000), "Not AMD64 DLL"
    exp_rva = struct.unpack_from("<I", data, opt_off + 112)[0]
    assert exp_rva != 0, "No PE export table"
    sec_off = opt_off + opt_sz
    secs = []
    for i in range(num_sec):
        o = sec_off + i * 40
        vsz, vrva, rsz, rptr = struct.unpack_from("<IIII", data, o + 8)
        secs.append((vrva, max(vsz, rsz), rptr))
    for vrva, sz, rptr in secs:
        if vrva <= exp_rva < vrva + sz:
            eo = rptr + (exp_rva - vrva)
            n_funcs, n_names = struct.unpack_from("<II", data, eo + 20)
            assert n_funcs == n_names, f"Export count mismatch: funcs={n_funcs} names={n_names}"
            return n_names
    raise ValueError(f"Export RVA {exp_rva:#x} not mapped")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ext", required=True)
    ap.add_argument("--expected-exports", type=int, required=True)
    ap.add_argument("--expected-inner-count", type=int, required=True)
    args = ap.parse_args()

    zips = glob.glob("dist/*.zip")
    assert len(zips) == 1, f"Expected 1 zip in dist/, got {zips}"
    with zipfile.ZipFile(zips[0]) as z:
        names = [e.filename for e in z.infolist() if not e.is_dir()]
        assert len(names) == args.expected_inner_count, (
            f"Inner member count mismatch: got {len(names)}, expected {args.expected_inner_count}: {sorted(names)}"
        )
        dll_path = f"lib/{args.ext}.dll"
        assert dll_path in names, f"Missing {dll_path}"
        dll_bytes = z.read(dll_path)
    n_exp = pe_export_count(dll_bytes)
    dll_sha = hashlib.sha256(dll_bytes).hexdigest()
    print(f"PASS {args.ext}: inner={len(names)} exports={n_exp} dll_sha256={dll_sha}")
    assert n_exp == args.expected_exports, (
        f"Export count mismatch for {dll_path}: got {n_exp}, expected {args.expected_exports}"
    )


if __name__ == "__main__":
    main()
