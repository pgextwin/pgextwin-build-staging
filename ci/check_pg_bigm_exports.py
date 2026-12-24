"""Verify _PG_init is exported in rebuilt dist/*.zip -> lib/pg_bigm.dll."""
import glob
import struct
import zipfile

zips = glob.glob("dist/*.zip")
assert len(zips) == 1, f"Expected 1 zip, got {zips}"
with zipfile.ZipFile(zips[0]) as z:
    b = z.read("lib/pg_bigm.dll")

pe = struct.unpack_from("<I", b, 60)[0]
assert b[pe:pe + 4] == b"PE\0\0", "Missing PE signature"
num_sec = struct.unpack_from("<H", b, pe + 6)[0]
opt_sz = struct.unpack_from("<H", b, pe + 20)[0]
opt_off = pe + 24
exp_rva = struct.unpack_from("<I", b, opt_off + 112)[0]
assert exp_rva != 0, "No PE export table"

sec_off = opt_off + opt_sz
secs = []
for i in range(num_sec):
    o = sec_off + i * 40
    vsz, vrva, rsz, rptr = struct.unpack_from("<IIII", b, o + 8)
    secs.append((vrva, max(vsz, rsz), rptr))


def rva2off(rva: int) -> int:
    for vrva, sz, rptr in secs:
        if vrva <= rva < vrva + sz:
            return rptr + (rva - vrva)
    raise ValueError(f"RVA {rva:#x} not mapped")


eo = rva2off(exp_rva)
n_names = struct.unpack_from("<I", b, eo + 24)[0]
names_rva = struct.unpack_from("<I", b, eo + 32)[0]
names_off = rva2off(names_rva)

exports = []
for i in range(n_names):
    nrva = struct.unpack_from("<I", b, names_off + i * 4)[0]
    no = rva2off(nrva)
    end = b.index(b"\0", no)
    exports.append(b[no:end].decode("ascii"))

print("EXPORTED SYMBOLS:", exports)
assert "_PG_init" in exports, f"_PG_init missing from exports: {exports}"
print("PASS: _PG_init is exported in rebuilt lib/pg_bigm.dll")
