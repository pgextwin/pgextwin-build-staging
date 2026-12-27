"""Direct caller input for the existing #1293 fixed-supply connection.

CLI prints one unsigned fixed-input row only. The callable run() belongs inside
Muse's existing true-ticket-admitted same Run; it is not a ticket validator,
workflow, download implementation or standalone authorization mechanism.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

INPUTS = Path(__file__).with_name("supply-inputs.json")


def select(slot, document):
    rows = [r for r in document["slots"] if r["slot"] == slot]
    if len(rows) != 1:
        raise ValueError("UNREVIEWED_SUPPLY_SLOT")
    return rows[0]


def central_command(row, runner, central_args, actual_head):
    """Keep the existing normal producer argv unchanged, verify its slot binding."""
    args = list(central_args)
    def value(flag):
        hits = [i for i, item in enumerate(args) if item.casefold() == flag.casefold()]
        if len(hits) != 1 or hits[0] + 1 == len(args):
            raise ValueError("EXACT_EXISTING_CENTRAL_ARGV_REQUIRED")
        return args[hits[0] + 1]
    matrix = json.loads(value("-MatrixJson"))
    if (value("-ExtensionName") != row["extension"]
            or int(matrix["major"]) != row["pgMajor"]
            or matrix["upstreamCommit"] != row["source"]["commit"]
            or value("-UpstreamRepository") != row["source"]["repository"]
            or value("-BuildCommit") != actual_head
            or value("-BuildMode") != "normal"
            or any(a.casefold() in ("-pinnedwinflexarchivepath",
                                   "-pinnedpgcoresourcearchivepath",
                                   "-pinnedcurlsourcearchivepath") for a in args)):
        raise ValueError("EXACT_EXISTING_CENTRAL_SLOT_REQUIRED")
    return ["pwsh", "-NoProfile", "-File", str(runner), *args]


def run(*, slot, document, actual_head, original_verified_approval,
        original_host_receipt_raw, host, owned_run_root, supply,
        actual_clean_runner, actual_central_args, run_process=subprocess.run):
    """The enclosing current Run has already verified genuine scope and approval.

    Reuse the exact original #821 receipt file; use the existing #1293 supply
    function, which does fixed GET, member comparison, owned cleanup and no other GET.
    """
    row = select(slot, document)
    expected = row["hostReceipt"]
    if (len(original_host_receipt_raw) != expected["bytes"]
            or hashlib.sha256(original_host_receipt_raw).hexdigest() != expected["sha256"]):
        raise ValueError("EXACT_ORIGINAL_HOST_RECEIPT_REQUIRED")
    command = central_command(row, actual_clean_runner, actual_central_args, actual_head)
    if original_verified_approval.get("workflow_head") != actual_head:
        raise ValueError("EXISTING_APPROVAL_HEAD_REQUIRED")
    def invoke(name, path):
        if name != row["runnerParameter"]:
            raise ValueError("EXACT_SELECTED_SUPPLY_ARGUMENT_REQUIRED")
        return run_process([*command, name, path], check=True).returncode
    return supply.invoke_with_supply(slot=slot, approval=original_verified_approval,
        prior_host_receipt=json.loads(original_host_receipt_raw), host=host,
        owned_run_root=owned_run_root, invoke=invoke)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot", required=True)
    args = parser.parse_args()
    print(json.dumps(select(args.slot, json.loads(INPUTS.read_text(encoding="utf-8"))),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
