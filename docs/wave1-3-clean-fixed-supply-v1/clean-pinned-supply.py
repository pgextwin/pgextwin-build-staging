"""Same-Run caller adapter for the reviewed #594/#675 local-original producer.
Call only after the enclosing candidate caller validates the genuine per-slot ticket,
source, SDK and actual run identity. No CLI, workflow, authorization creation or
new downloader; use the reviewed host-intake-9 contract and download function.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib


def supply_key(slot):
    extension, major = slot.split("|")
    if major not in ("15", "16", "17", "18", "19"):
        raise ValueError("UNREVIEWED_SUPPLY_SLOT")
    if extension == "pg_tle" or extension == "pg_hint_plan" and major in ("17", "18", "19"):
        return "winflex", "winflex"
    if extension == "pg_hint_plan":
        return ("pg-core:15.20" if major == "15" else "pg-core:16.16"), "pg_core"
    if extension == "http":
        return "curl", "curl"
    raise ValueError("UNREVIEWED_SUPPLY_SLOT")


def invoke_with_supply(*, slot, approval, prior_host_receipt, host, owned_run_root, invoke):
    """Return (runner result, bounded observation); invoke receives ONE local path argument.
    'approval' and 'prior_host_receipt' are the original decoded files verified
    by the enclosing real-Run admission, not worksheet values or a new approval.
    'host' is the existing reviewed host-intake-9.py module; invoke must synchronously
    call the existing central producer on the actual same major and build tree.
    """
    key, prefix = supply_key(slot)
    composer, bridge, modules, specs = host.contract()
    spec = specs[key]
    if (approval.get("approved") is not True or approval.get("slot_key") != slot
            or approval.get("allow_pinned_" + prefix + "_get") is not True
            or approval.get(prefix + "_url") != spec["officialOrigin"]
            or approval.get(prefix + "_sha256") != spec["sha256"]
            or (prefix == "pg_core" and approval.get("pg_core_bytes") != spec["bytes"])):
        raise ValueError("EXPLICIT_FIXED_ORIGINAL_GRANT_REQUIRED")
    if (prior_host_receipt.get("key") != key
            or prior_host_receipt.get("status") != "EXACT_STATIC_LOCAL_BYTES_ONLY"
            or prior_host_receipt.get("platformObserved") != "Windows"
            or prior_host_receipt.get("executedOriginal") is not False
            or prior_host_receipt.get("actual") is None):
        raise ValueError("EXACT_PRIOR_HOST_RECEIPT_REQUIRED")

    with TemporaryDirectory(prefix="pgextwin-same-run-supply-", dir=owned_run_root) as directory:
        path = Path(directory) / spec["filename"]
        download = host.download(spec, path)
        actual = composer.host_intake(spec, path, bridge, *modules)
        if (actual.get("status") != "EXACT_STATIC_LOCAL_BYTES_ONLY"
                or actual.get("platformObserved") != "Windows"
                or actual.get("actual") != prior_host_receipt["actual"]):
            raise ValueError("SAME_RUN_ORIGINAL_STATIC_IDENTITY")
        result = invoke("-" + spec["hostArgument"], str(path))
        if path.stat().st_size != spec["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest() != spec["sha256"]:
            raise ValueError("FIXED_ORIGINAL_CHANGED_DURING_USE")
    # TemporaryDirectory completed normally; no original or local path emitted.
    observation = {"slot": slot, "key": key, "download": download,
                   "actualStaticReceipt": actual, "originalDeleted": True,
                   "formalBindingCount": 0}
    return result, observation
