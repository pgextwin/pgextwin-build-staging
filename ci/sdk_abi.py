"""Inspect exact pinned selected EDB SDK headers, postgres.lib, and postgres.exe ABI facts in-memory."""
import hashlib
import re
import struct

# Candidate server header inventory from #536 / #533 section 5
REQUIRED_HEADERS = [
    "pgsql/include/server/postgres.h",
    "pgsql/include/server/fmgr.h",
    "pgsql/include/server/pg_config.h",
    "pgsql/include/server/pg_config_ext.h",
    "pgsql/include/server/pg_config_os.h",
    "pgsql/include/server/pgstat.h",
    "pgsql/include/server/access/relscan.h",
    "pgsql/include/server/access/skey.h",
    "pgsql/include/server/access/amapi.h",
    "pgsql/include/server/access/genam.h",
    "pgsql/include/server/access/htup_details.h",
    "pgsql/include/server/access/tupdesc.h",
    "pgsql/include/server/access/tableam.h",
    "pgsql/include/server/catalog/dependency.h",
    "pgsql/include/server/catalog/pg_am.h",
    "pgsql/include/server/catalog/pg_am_d.h",
    "pgsql/include/server/catalog/pg_language.h",
    "pgsql/include/server/catalog/pg_language_d.h",
    "pgsql/include/server/catalog/pg_namespace.h",
    "pgsql/include/server/catalog/pg_namespace_d.h",
    "pgsql/include/server/catalog/pg_operator.h",
    "pgsql/include/server/catalog/pg_operator_d.h",
    "pgsql/include/server/catalog/pg_opfamily.h",
    "pgsql/include/server/catalog/pg_opfamily_d.h",
    "pgsql/include/server/catalog/pg_proc.h",
    "pgsql/include/server/catalog/pg_proc_d.h",
    "pgsql/include/server/catalog/pg_type.h",
    "pgsql/include/server/catalog/pg_type_d.h",
    "pgsql/include/server/commands/extension.h",
    "pgsql/include/server/tsearch/ts_type.h",
    "pgsql/include/server/utils/rel.h",
    "pgsql/include/server/utils/relcache.h",
    "pgsql/include/server/utils/datum.h",
    "pgsql/include/server/utils/memutils.h",
    "pgsql/include/server/utils/float.h",
    "pgsql/include/server/utils/typcache.h",
    "pgsql/include/server/utils/lsyscache.h",
    "pgsql/include/server/utils/syscache.h",
    "pgsql/include/server/utils/builtins.h",
    "pgsql/include/server/utils/fmgroids.h",
    "pgsql/include/server/port/win32.h",
    "pgsql/include/server/port/win32_msvc.h",
]

# Candidate link/import symbols referenced by #536 (rum-composite-all-candidates.PROPOSAL.patch)
# and #529 (41bce05d) / #533 section 5.
CANDIDATE_SYMBOLS = [
    "getExtensionOfObject",
    "get_extension_oid",
    "get_func_signature",
    "get_func_rettype",
    "get_opfamily_member",
    "get_op_opfamily_sortfamily",
    "get_opcode",
    "get_opname",
    "RelationGetIndexPredicate",
    "RelationGetIndexExpressions",
    "SearchSysCache1",
    "SysCacheGetAttr",
    "ReleaseSysCache",
    "lookup_rowtype_tupdesc",
    "DecrTupleDescRefCount",
    "nocachegetattr",
    "heap_getsysattr",
    "getmissingattr",
    "pg_detoast_datum",
    "pg_detoast_datum_copy",
    "text_to_cstring",
    "palloc",
    "palloc0",
    "pfree",
    "MemoryContextReset",
    "MemoryContextAllocZero",
    "Float4GetDatum",
    "Float8GetDatum",
    "get_float4_infinity",
    "get_float8_infinity",
    "IsBinaryCoercible",
    "getBaseType",
    "format_type_be",
    "ProcessInterrupts",
    "InterruptPending",
    "QueryCancelPending",
]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_pe_exports(data: bytes) -> set[str]:
    """Parse AMD64 PE32+ export name table in pure Python."""
    if len(data) < 64 or data[:2] != b"MZ":
        return set()
    pe = struct.unpack_from("<I", data, 60)[0]
    if pe < 64 or pe + 24 > len(data) or data[pe : pe + 4] != b"PE\0\0":
        return set()
    machine, num_sec = struct.unpack_from("<HH", data, pe + 4)
    opt_sz = struct.unpack_from("<H", data, pe + 20)[0]
    opt_off = pe + 24
    if machine != 0x8664 or opt_off + 120 > len(data):
        return set()
    magic = struct.unpack_from("<H", data, opt_off)[0]
    if magic != 0x20B:
        return set()
    exp_rva, exp_sz = struct.unpack_from("<II", data, opt_off + 112)
    if exp_rva == 0 or exp_sz == 0:
        return set()
    sec_off = opt_off + opt_sz
    sections = []
    for i in range(num_sec):
        o = sec_off + i * 40
        if o + 40 > len(data):
            break
        vsz, vrva, rsz, rptr = struct.unpack_from("<IIII", data, o + 8)
        sections.append((vrva, max(vsz, rsz), rptr))

    def rva_to_off(rva: int):
        for vrva, sz, rptr in sections:
            if vrva <= rva < vrva + sz:
                off = rptr + (rva - vrva)
                if off < len(data):
                    return off
        return None

    eo = rva_to_off(exp_rva)
    if eo is None or eo + 40 > len(data):
        return set()
    num_names = struct.unpack_from("<I", data, eo + 24)[0]
    names_rva = struct.unpack_from("<I", data, eo + 32)[0]
    no = rva_to_off(names_rva)
    if no is None:
        return set()
    names = set()
    for i in range(num_names):
        if no + (i + 1) * 4 > len(data):
            break
        nrva = struct.unpack_from("<I", data, no + i * 4)[0]
        soff = rva_to_off(nrva)
        if soff is None:
            continue
        end = data.find(b"\0", soff)
        if end > soff:
            names.add(data[soff:end].decode("ascii", "replace"))
    return names


def parse_coff_lib_symbols(data: bytes) -> set[str]:
    """Extract exported symbol names from a Windows COFF import library (.lib)."""
    if len(data) < 8 or data[:8] != b"!<arch>\n":
        return set()
    symbols = set()
    pos = 8
    linker_member_idx = 0
    while pos + 60 <= len(data):
        hdr = data[pos : pos + 60]
        if hdr[58:60] != b"`\n":
            break
        name = hdr[:16].decode("ascii", "replace").strip()
        try:
            size = int(hdr[48:58].decode("ascii").strip())
        except ValueError:
            break
        body_start = pos + 60
        body_end = body_start + size
        if body_end > len(data):
            break
        body = data[body_start:body_end]
        if name == "/" and linker_member_idx == 0:
            # First linker member: big-endian count, count*4 offsets, then NUL-terminated names
            linker_member_idx += 1
            if len(body) >= 4:
                n = struct.unpack_from(">I", body, 0)[0]
                str_off = 4 + 4 * n
                if str_off < len(body):
                    for raw in body[str_off:].split(b"\0"):
                        if raw:
                            s = raw.decode("ascii", "replace")
                            symbols.add(s)
                            if s.startswith("__imp_"):
                                symbols.add(s[6:])
        elif name == "/" and linker_member_idx == 1:
            # Second linker member: little-endian m members, m*4 offsets, k symbols, k*2 indices, then names
            linker_member_idx += 1
            if len(body) >= 4:
                m = struct.unpack_from("<I", body, 0)[0]
                k_off = 4 + 4 * m
                if k_off + 4 <= len(body):
                    k = struct.unpack_from("<I", body, k_off)[0]
                    str_off = k_off + 4 + 2 * k
                    if str_off < len(body):
                        for raw in body[str_off:].split(b"\0"):
                            if raw:
                                s = raw.decode("ascii", "replace")
                                symbols.add(s)
                                if s.startswith("__imp_"):
                                    symbols.add(s[6:])
            break
        pos = body_end + (body_end & 1)
    return symbols


def _extract_header_facts(texts: dict[str, str]) -> dict:
    facts = {}
    pg_cfg = texts.get("pgsql/include/server/pg_config.h", "")
    m_ver = re.search(r'#define\s+PG_VERSION_STR\s+"([^"]+)"', pg_cfg)
    m_num = re.search(r"#define\s+PG_VERSION_NUM\s+(\d+)", pg_cfg)
    facts["pgVersionStr"] = m_ver.group(1) if m_ver else None
    facts["pgVersionNum"] = int(m_num.group(1)) if m_num else None

    fmgroids = texts.get("pgsql/include/server/utils/fmgroids.h", "")
    m_gin = re.search(r"#define\s+F_GIN_CMP_TSLEXEME\s+(\d+)", fmgroids)
    facts["F_GIN_CMP_TSLEXEME"] = int(m_gin.group(1)) if m_gin else None

    flt = texts.get("pgsql/include/server/utils/float.h", "")
    facts["get_float4_infinity_static_inline"] = bool(
        re.search(r"static\s+inline\s+float4\s+get_float4_infinity\s*\(", flt)
    )
    facts["get_float8_infinity_static_inline"] = bool(
        re.search(r"static\s+inline\s+float8\s+get_float8_infinity\s*\(", flt)
    )

    pg_h = texts.get("pgsql/include/server/postgres.h", "")
    facts["Float4GetDatum_in_postgres_h"] = "Float4GetDatum" in pg_h
    facts["Float8GetDatum_in_postgres_h"] = "Float8GetDatum" in pg_h

    relscan = texts.get("pgsql/include/server/access/relscan.h", "")
    facts["relscanFields"] = {
        f: (f in relscan)
        for f in ("xs_recheck", "xs_recheckorderby", "xs_orderbyvals", "xs_orderbynulls", "numberOfOrderBys")
    }
    return facts


def inspect_sdk_zip(zf) -> dict:
    """Inspect pinned selected EDB SDK ZIP in-memory for #536/#533 section 5 ABI inventory."""
    by_name = {info.filename: info for info in zf.infolist() if not info.is_dir()}
    headers = {}
    missing_headers = []
    texts = {}
    for path in REQUIRED_HEADERS:
        info = by_name.get(path)
        if info is None:
            headers[path] = {"present": False}
            missing_headers.append(path)
        else:
            raw = zf.read(info)
            headers[path] = {"present": True, "bytes": len(raw), "sha256": _sha256(raw)}
            if path in (
                "pgsql/include/server/pg_config.h",
                "pgsql/include/server/utils/fmgroids.h",
                "pgsql/include/server/utils/float.h",
                "pgsql/include/server/postgres.h",
                "pgsql/include/server/access/relscan.h",
            ):
                texts[path] = raw.decode("utf-8", "replace")

    header_facts = _extract_header_facts(texts)

    exe_info = by_name.get("pgsql/bin/postgres.exe")
    lib_info = by_name.get("pgsql/lib/postgres.lib")
    exe_exports = set()
    lib_symbols = set()
    exe_meta = {"present": False}
    lib_meta = {"present": False}

    if exe_info is not None:
        exe_bytes = zf.read(exe_info)
        exe_exports = parse_pe_exports(exe_bytes)
        exe_meta = {
            "present": True,
            "bytes": len(exe_bytes),
            "sha256": _sha256(exe_bytes),
            "exportCount": len(exe_exports),
        }
        del exe_bytes

    if lib_info is not None:
        lib_bytes = zf.read(lib_info)
        lib_symbols = parse_coff_lib_symbols(lib_bytes)
        lib_meta = {
            "present": True,
            "bytes": len(lib_bytes),
            "sha256": _sha256(lib_bytes),
            "symbolCount": len(lib_symbols),
        }
        del lib_bytes

    symbol_matrix = {}
    for sym in CANDIDATE_SYMBOLS:
        symbol_matrix[sym] = {
            "inPostgresExeExports": sym in exe_exports,
            "inPostgresLib": sym in lib_symbols,
            "inPostgresLibImp": ("__imp_" + sym) in lib_symbols,
        }

    return {
        "requiredHeaderCount": len(REQUIRED_HEADERS),
        "presentHeaderCount": len(REQUIRED_HEADERS) - len(missing_headers),
        "missingHeaders": missing_headers,
        "headers": headers,
        "headerFacts": header_facts,
        "postgresExe": exe_meta,
        "postgresLib": lib_meta,
        "candidateSymbolMatrix": symbol_matrix,
    }
