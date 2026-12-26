#!/usr/bin/env python3
"""Offline tests for HOLD-IMPL-03 sole bounded readback artifact wiring (#622/#662 compatible).
No actual Run, Windows host, workflow_dispatch, signing, publication, or formal binding.
"""
import io, json, pathlib, stat, zipfile
try:
    import yaml
except ImportError:
    yaml = None

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[1]
UPLOAD_ACTION = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
WORKFLOWS = (
    ROOT / ".github/workflows/central-extension-attested.yml",
    ROOT / ".github/workflows/record16-extension-attested.yml",
)
READBACK_NAME = "single-slot-final-readback-${{ github.run_id }}-a${{ github.run_attempt }}"
PACKAGE_NAME = "single-slot-final-package-${{ github.run_id }}-a${{ github.run_attempt }}"
COMBINED_NAME = "single-slot-final-${{ github.run_id }}-a${{ github.run_attempt }}"
READBACK_PATH = "${{ runner.temp }}/pgextwin-single-slot-final-${{ github.run_id }}/readback.json"
PACKAGE_PATH = "${{ runner.temp }}/pgextwin-single-slot-final-${{ github.run_id }}/unsigned-inner.zip"


def parse_upload_steps(text):
    if yaml is not None:
        doc = yaml.safe_load(text)
        steps = []
        for job in doc["jobs"].values():
            for st in job.get("steps", []):
                if st.get("uses") == UPLOAD_ACTION:
                    w = st["with"]
                    raw_path = w["path"]
                    paths = [ln.strip() for ln in str(raw_path).splitlines() if ln.strip()]
                    steps.append({
                        "name": w["name"],
                        "paths": paths,
                        "if_no_files_found": w.get("if-no-files-found"),
                        "retention_days": w.get("retention-days"),
                        "if_cond": st.get("if"),
                    })
        return steps
    raise RuntimeError("PyYAML required for workflow verification")


def make_outer(members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for k, v in members.items():
            z.writestr(k, v)
    return buf.getvalue()


def verify_sole_readback_outer(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.namelist() != ["readback.json"]:
            raise ValueError("SOLE_BOUNDED_READBACK_REQUIRED")
        e = z.getinfo("readback.json")
        kind = stat.S_IFMT((e.external_attr >> 16) & 0xFFFF)
        if not (0 < e.file_size <= 262144 and not (e.flag_bits & 1) and kind in (0, stat.S_IFREG)):
            raise ValueError("BOUNDED_READBACK_MEMBER")
        return json.loads(z.read(e))


def reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("expected rejection")


def main():
    count = 0
    for wf_path in WORKFLOWS:
        text = wf_path.read_text(encoding="utf-8")
        uploads = parse_upload_steps(text)
        by_name = {u["name"]: u for u in uploads}
        assert len(uploads) == 3 and len(by_name) == 3, (wf_path.name, uploads)
        count += 1

        # 1. Existing combined diagnostic artifact preserved unchanged
        comb = by_name[COMBINED_NAME]
        assert comb["paths"] == [READBACK_PATH, PACKAGE_PATH]
        assert comb["if_no_files_found"] == "error" and comb["retention_days"] == 3 and comb["if_cond"] == "always()"
        count += 1

        # 2. Dedicated sole bounded readback artifact (#622 SOLE_BOUNDED_READBACK_REQUIRED / #662 CONNECTED_SOLE_REVIEWED_READBACK)
        rb = by_name[READBACK_NAME]
        assert rb["paths"] == [READBACK_PATH], rb
        assert rb["if_no_files_found"] == "error" and rb["retention_days"] == 3 and rb["if_cond"] == "always()"
        count += 1

        # 3. Dedicated separate unsigned package artifact (no repacking needed; ignore when runtime_witness emits no inner ZIP)
        pkg = by_name[PACKAGE_NAME]
        assert pkg["paths"] == [PACKAGE_PATH], pkg
        assert pkg["if_no_files_found"] == "ignore" and pkg["retention_days"] == 3 and pkg["if_cond"] == "always()"
        count += 1

    # 4. Positive/negative simulation of #622/#662 sole-readback invariant
    sample_rb = json.dumps({"schema": "pgextwin.final-private-build-readback/v1", "formalBindingCount": 0}).encode("utf-8")
    sole_outer = make_outer({"readback.json": sample_rb})
    parsed = verify_sole_readback_outer(sole_outer)
    assert parsed["formalBindingCount"] == 0
    count += 1

    combined_outer = make_outer({"readback.json": sample_rb, "unsigned-inner.zip": b"PK\x05\x06" + b"\x00" * 18})
    reject(lambda: verify_sole_readback_outer(combined_outer))
    count += 1

    wrong_name_outer = make_outer({"other.json": sample_rb})
    reject(lambda: verify_sole_readback_outer(wrong_name_outer))
    count += 1

    print(
        f"SOLE_BOUNDED_READBACK_WIRE_OK assertions={count} workflows={len(WORKFLOWS)}/2 "
        f"formalBindingCount=0; no GET/Windows/approval/dispatch"
    )


if __name__ == "__main__":
    main()
