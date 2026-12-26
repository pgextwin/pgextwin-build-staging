"""Read pinned staging packs without checking out or executing PR code."""
import argparse
from pathlib import Path
import subprocess

from slot_wave import SINGLE, need, parse, dump, roster, sha

HERE = Path(__file__).resolve().parent


def fetch():
    pins = (HERE / "packs.tsv").read_text().splitlines()
    refs = [line.split() for line in pins]
    git = ["git", "-C", str(HERE.parents[1])]
    subprocess.run(git + ["fetch", "--no-tags", "--depth=1", "origin"] +
                   [f"refs/pull/{n}/head" for n, _ in refs], check=True)
    for n, head in refs:
        paths = subprocess.check_output(git + ["ls-tree", "-r", "--name-only", head, "docs"])
        path, = [p for p in paths.decode().splitlines() if p.endswith("dispatch-inputs.json")]
        yield int(n), parse(subprocess.check_output(git + ["show", head + ":" + path]))


def metadata(root):
    base = root / "metadata/final-private-prep"
    others = parse((base / "slot-plan.json").read_bytes())["otherSlots"]
    recipes = parse((base / "effective-recipes.json").read_bytes())["slots"]
    index = {r["slot_key"]: i for i, r in enumerate(others, 46)}
    by_key = {r["slot_key"]: r for r in recipes}
    need(len(index) == len(others) == 251 and len(by_key) == len(recipes) == 296, "candidate roster")
    return index, by_key


def normalize(pr, pack, row, index, recipes):
    key = row["slot"]
    number = index[key]
    recipe = recipes[key]
    need(row["pgMajor"] == recipe["pg_major"] and row["pgVersion"] == recipe["pg_version"]
         and key == f"{recipe['extension']}|{recipe['pg_major']}", "slot mismatch")
    if key.startswith("q3c|"):
        need(pr == 697 and row["sdk"]["sha256"] == recipe["expected_sdk_sha256"]
             and pack["upstream"]["commit"] == recipe["upstream_commit"], "Q3C pins")
        return dict(seq=number, slot=key, pr=pr, status="SKIP_ALREADY_BUILT")
    fields = row.get("workflowDispatchInputs")
    if "workflowDispatchDirectInputs" in row:
        need(row["seq"] == number <= 37, "priority ordinal")
        values = row["workflowDispatchDirectInputs"]["directPayloadTemplate"]
        e = row["pr700ParityFixedPins"]
        audit = e["recipeAuditInPr680"]
        previous = audit["deliveryIndexEffectiveRecipeSha256"]
        pins = [e["sourcePin"]["commit"], audit["deliveryIndexManifestSha256"],
                e["sdkPin"]["sha256"], e["sdkPin"]["bytes"]]
    elif "ordinalIn296" in row:
        need(row["ordinalIn296"] == number, "ordinal mismatch")
        values = {k: v["value"] for k, v in fields.items()}
        e = row["sourceAndRecipeEvidence"]
        previous = e["effectiveRecipeSha256"]
        pins = [e["upstreamCommit"], e["manifestSha256"], e["expectedSdkSha256"], e["expectedSdkBytes"]]
    else:
        need(key.startswith("plpgsql_check|"), "unknown pack")
        values = fields
        e = row["fixedInputs"]
        previous = e["effectiveRecipeSha256OnLiveHead"]
        pins = [e["upstreamCommit"], e["manifestSha256OnLiveHead"],
                e["sdkExpected"]["sha256"], e["sdkExpected"]["bytes"]]
    need(set(values) == SINGLE and values["slot"] == key, "workflow inputs")
    current = [recipe[k] for k in ("upstream_commit", "manifest_sha256",
                                   "expected_sdk_sha256", "expected_sdk_bytes")]
    return dict(seq=number, slot=key, pr=pr, status="HOLD", inputs=values,
                pinsMatch=pins == current, recipeMatches=previous == recipe["effective_recipe_sha256"],
                blockers=row.get("blockerIds", row.get("activeBlockerIds", [])),
                receiptFields=row.get("dynamicReceiptFields", row.get("nullDynamicAndVerificationInputs", {})))


def inventory(root, packs):
    index, recipes = metadata(root)
    rows = {}
    for pr, pack in packs:
        for row in pack["slots"]:
            item = normalize(pr, pack, row, index, recipes)
            need(item["slot"] not in rows, "duplicate slot")
            rows[item["slot"]] = item
    need(rows.keys() == index.keys(), "incomplete roster")
    return sorted(rows.values(), key=lambda item: item["seq"])


def proposal(root, items, slots, head):
    """Refresh only observable pins. The result still requires explicit route and owner review."""
    roster(slots)
    _, recipes = metadata(root)
    by_slot = {r["slot"]: r for r in items}
    rows = []
    for key in slots:
        source, recipe = by_slot[key], recipes[key]
        need(source["pinsMatch"] and not any(v is not None for v in source["receiptFields"].values()),
             "source, SDK or prior evidence changed")
        inputs = source["inputs"]
        need(all(v is None for k, v in inputs.items() if k not in ("expected_commit", "slot")),
             "conflicting inputs")
        need(sha((root / "build" / recipe["recipe_path"]).read_bytes()) == recipe["manifest_sha256"],
             "manifest drift")
        values = dict(inputs, expected_commit=head)
        evidence = dict(upstreamCommit=recipe["upstream_commit"], manifestSha256=recipe["manifest_sha256"],
                        expectedSdkSha256=recipe["expected_sdk_sha256"], expectedSdkBytes=recipe["expected_sdk_bytes"],
                        effectiveRecipeSha256=recipe["effective_recipe_sha256"])
        rows.append(dict(slot=key, ordinalIn296=source["seq"], pgMajor=recipe["pg_major"],
                         pgVersion=recipe["pg_version"], sourcePackPr=source["pr"],
                         ready=False, verdict="NO_GO_HOLD", blockerIds=source["blockers"],
                         sourceAndRecipeEvidence=evidence, dynamicReceiptFields=source["receiptFields"],
                         workflowDispatchInputs={k: {"value": v} for k, v in values.items()}))
    return dict(status="NO_GO_HOLD", slots=rows)


def plan_waves(root):
    """Group all 251 otherSlots with all PG versions per extension batched together."""
    base = root / "metadata/final-private-prep"
    others = parse((base / "slot-plan.json").read_bytes())["otherSlots"]
    need(len(others) == 251, "candidate roster")
    mpath = base / "notice-61-slot-manifest.json"
    notice_by_slot = {}
    if mpath.exists():
        manifest = parse(mpath.read_bytes())
        need(manifest.get("formalBindingCount") == 0 and len(manifest.get("slots", [])) == 61, "NOTICE-61 manifest")
        notice_by_slot = {r["slot_key"]: r for r in manifest["slots"]}

    def group_by_ext(rows):
        grouped = {}
        for r in rows:
            grouped.setdefault(r["extension"], []).append(r["slot_key"])
        waves = []
        for ext in sorted(grouped):
            slots = sorted(grouped[ext], key=lambda s: int(s.split("|")[1]))
            need(1 <= len(slots) <= 5, "extension wave width")
            waves.append(dict(extension=ext, width=len(slots), slots=slots))
        return waves

    q3c = [r["slot_key"] for r in others if r["extension"] == "q3c"]
    plpgsql = [r["slot_key"] for r in others if r["extension"] == "plpgsql_check"]
    n_clean_rows = [r for r in others if r["slot_key"] in notice_by_slot
                    and notice_by_slot[r["slot_key"]].get("adapter_external_fetch_kind") is None
                    and r["slot_key"] != "pgmq|15"]
    n_wave2_rows = [r for r in others if r["slot_key"] in notice_by_slot
                    and notice_by_slot[r["slot_key"]].get("adapter_external_fetch_kind") == "meson-ninja-pypi-wheels"]
    n_wave3_rows = [r for r in others if r["slot_key"] in notice_by_slot
                    and notice_by_slot[r["slot_key"]].get("adapter_external_fetch_kind") == "h3-core-cmake-fetchcontent"]
    hold_rows = [r for r in others if r["slot_key"] not in notice_by_slot
                 and r["extension"] not in ("q3c", "plpgsql_check")]

    return dict(
        schema="pgextwin.bounded-private-slot-wave-plan/v1",
        formalBindingCount=0,
        otherSlotsTotal=len(others),
        alreadyBuilt=dict(
            q3c=dict(count=len(q3c), slots=q3c, note="built 5/5 (PR #697)"),
            plpgsql_check=dict(count=len(plpgsql), slots=plpgsql, note="built 5/5 BUILD_COMPARE (PR #818)"),
        ),
        notice61=dict(
            total=len(notice_by_slot),
            wave0Canary=dict(count=1 if "pgmq|15" in notice_by_slot else 0,
                             slots=["pgmq|15"] if "pgmq|15" in notice_by_slot else []),
            wave1Clean=dict(count=len(n_clean_rows), waves=group_by_ext(n_clean_rows)),
            wave2MesonNinja=dict(count=len(n_wave2_rows), gate="allow_pinned_meson_ninja_get or offline wheels",
                                 waves=group_by_ext(n_wave2_rows)),
            wave3H3FetchContent=dict(count=len(n_wave3_rows), gate="allow_pinned_h3_core_fetch_get or offline source",
                                     waves=group_by_ext(n_wave3_rows)),
        ),
        remainingOtherSlotsHold=dict(
            count=len(hold_rows),
            status="NO_GO_HOLD",
            waves=group_by_ext(hold_rows),
        ),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("--cache", type=Path, help="offline directory of PR-number.json files")
    cli.add_argument("--propose", nargs="+", help="select up to five keys for a refreshed HOLD worksheet")
    cli.add_argument("--plan-waves", action="store_true",
                     help="emit extension-grouped wave plan for all 251 otherSlots")
    args = cli.parse_args()
    if args.plan_waves:
        print(dump(plan_waves(args.candidate)).decode())
    else:
        packs = ((int(path.stem), parse(path.read_bytes())) for path in args.cache.glob("*.json")) if args.cache else fetch()
        items = inventory(args.candidate, packs)
        if args.propose:
            def git(*params):
                return subprocess.check_output(["git", "-C", args.candidate, *params]).decode().strip()
            need(not git("status", "--porcelain"), "clean candidate required")
            items = proposal(args.candidate, items, args.propose, git("rev-parse", "HEAD"))
        print(dump(items).decode())
