#!/usr/bin/env python3
import argparse
import copy
import hashlib
import json
import re
import urllib.request
from collections import Counter
from pathlib import Path

# Fixed public source input only. This verifies a machine projection, not
# publication, formal adoption, or a new site acceptance criterion.
SOURCES = json.loads(r'''{
  "catalog": {
    "repository": "pgextwin/catalog",
    "commit": "75b7d405f459c2a9afac62feb8b08974f950b27c",
    "path": "site/data/not-included.json",
    "blob": "ebae6530ff84e933a4666177222710374bcb01f3"
  },
  "classification": {
    "repository": "pgextwin/pgextwin-build-staging",
    "commit": "14ceac13b5a91eb0c3d892bd0fe1b1df3024c825",
    "path": "docs/not-included-4cat-30-direct-input-v1/not-included-4cat-30-direct-input.json",
    "blob": "524b1d2c9e19ae39e00a2c5a6e2fce67637730ae",
    "pr": 1833
  },
  "inProgress": {
    "repository": "pgextwin/catalog",
    "commit": "5343284d8fe2379ce7a172a24da6fd3e92e2069f",
    "path": "site/data/in-progress-candidate.json",
    "blob": "b807683e50f4f2b97b9699a70d2eed4abd09dcfa",
    "pr": 33
  },
  "unified": {
    "repository": "pgextwin/pgextwin-build-staging",
    "commit": "6d0b175da9c9e1386978e73d120f5567f1c1ba3d",
    "path": "docs/step6-in-progress-and-not-included-copy-bundle-v1/step6-website-copy-direct-input-bundle.json",
    "blob": "ce13a4b29d08d9e6e0922c4f5175c098d7fa09b4",
    "pr": 1850
  },
  "applyPatch": {
    "repository": "pgextwin/pgextwin-build-staging",
    "commit": "70baddd62a743b2fa87ab5fdc8f738eeae898a07",
    "path": "docs/step6-catalog-apply-patch-direct-input-v1/catalog-pr33-step6.patch",
    "blob": "a30e470410f028792c078b3cbaab8ef62a99ae47",
    "pr": 1853
  }
}''')
CATEGORIES = ("in-progress", "planned", "ineligible-by-terms", "out-of-scope")
FIELDS = {"id", "classification", "reasonPresent", "lastReviewedOnPresent", "officialUrlPresent"}


def require(value, label):
    if not value:
        raise ValueError(label)


def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def load_sources(directory, fetch):
    raw = {}
    for key, ref in SOURCES.items():
        if fetch:
            url = ("https://raw.githubusercontent.com/" + ref["repository"] + "/"
                   + ref["commit"] + "/" + ref["path"])
            with urllib.request.urlopen(url, timeout=30) as response:
                raw[key] = response.read()
        else:
            name = key + (".patch" if key == "applyPatch" else ".json")
            raw[key] = (directory / name).read_bytes()
        require(blob_sha(raw[key]) == ref["blob"], "source blob differs: " + key)
    return raw


def unique_rows(rows):
    ids = [x["id"] for x in rows]
    require(len(ids) == len(set(ids)), "duplicate catalog ID")
    return ids


def classification(groups):
    require([x["id"] for x in groups] == list(CATEGORIES), "record category order differs")
    result = {}
    for group in groups:
        category = group["id"]
        require(group["count"] == len(group["items"]), "record count differs")
        for row in group["items"]:
            require(row["category"] == category and row["id"] not in result,
                    "record category or uniqueness differs")
            result[row["id"]] = category
    return result


def apply_data_hunks(base, patch_bytes):
    path = "site/data/not-included.json"
    lines = patch_bytes.decode("utf-8").splitlines()
    start = lines.index("diff --git a/" + path + " b/" + path)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("diff --git ")), len(lines))
    part = lines[start:end]
    idx = re.fullmatch(r"index ([0-9a-f]+)\.\.([0-9a-f]+) 100644", part[1])
    require(idx and blob_sha(base).startswith(idx[1]), "data patch preimage blob differs")
    source = base.decode("utf-8").splitlines()
    out, position, i = [], 0, 4
    while i < len(part):
        hunk = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", part[i])
        require(hunk, "unexpected patch line")
        offset = int(hunk[1]) - 1
        require(offset >= position, "overlapping data hunks")
        out.extend(source[position:offset])
        position, i = offset, i + 1
        old_count, new_count = 0, 0
        while i < len(part) and not part[i].startswith("@@"):
            line = part[i]
            i += 1
            require(line and line[0] in " +-", "unexpected hunk line")
            if line[0] in " -":
                require(position < len(source) and source[position] == line[1:],
                        "data patch preimage differs")
                position += 1
                old_count += 1
            if line[0] in " +":
                out.append(line[1:])
                new_count += 1
        require(old_count == int(hunk[2] or 1) and new_count == int(hunk[4] or 1),
                "data patch count differs")
    out.extend(source[position:])
    post = ("\n".join(out) + "\n").encode("utf-8")
    require(blob_sha(post).startswith(idx[2]), "data patch postimage blob differs")
    return json.loads(post)


def present(value):
    return isinstance(value, str) and bool(value.strip())


def build_projection(raw):
    base = json.loads(raw["catalog"])
    record = json.loads(raw["classification"])
    listed = json.loads(raw["inProgress"])
    unified = json.loads(raw["unified"])
    rows = base["items"]
    ids = unique_rows(rows)
    require(len(ids) == record["totalCount"] == unified["notIncludedSection"]["totalCount"],
            "existing catalog/record item count differs")
    require(record["sourceAnchor"]["catalogHead"] == SOURCES["inProgress"]["commit"]
            == unified["sourceAnchor"]["catalogHead"], "classification source anchor differs")
    require(record["sourceAnchor"]["classificationConfirmedAt"] ==
            unified["sourceAnchor"]["classificationConfirmedAt"], "record timestamp differs")
    mapping = classification(record["categories"])
    require(mapping == classification(unified["notIncludedSection"]["categories"]),
            "classification records differ")
    require(set(mapping) == set(ids), "classification ID coverage differs")
    counts = dict(Counter(mapping.values()))
    require(counts == record["categoryCounts"] == unified["notIncludedSection"]["categoryCounts"],
            "existing record counts differ")
    require(listed["sourceStatus"] == "verified", "existing in-progress source status differs")
    historical_in_progress = listed["inProgressIds"]
    require(len(set(historical_in_progress)) == listed["actualCount"] == listed["expectedCount"]
            == counts["in-progress"], "existing in-progress record count differs")
    require(set(historical_in_progress) == {k for k, v in mapping.items() if v == "in-progress"}
            == {x["id"] for x in unified["inProgressSection"]["items"]},
            "existing in-progress mapping differs")

    # The existing fixed record marks this classification for reconfirmation.
    # Do not copy its note, infer any replacement, or force the historical count.
    note = listed["reviewNotes"]["pgagent"]
    require("分類" in note and "要再確認" in note, "classification uncertainty record differs")
    unresolved = {"pgagent"}

    post = apply_data_hunks(raw["catalog"], raw["applyPatch"])
    require(unique_rows(post["items"]) == ids, "existing patch changes catalog IDs/order")
    require({x["id"]: x["category"] for x in post["items"]} == mapping,
            "existing patch classification differs")
    require([{k: v for k, v in x.items() if k != "category"} for x in post["items"]] == rows,
            "existing patch changes catalog field values")
    projection = []
    for row in rows:
        reason = row.get("reason", {})
        projection.append({
            "id": row["id"],
            "classification": None if row["id"] in unresolved else mapping[row["id"]],
            "reasonPresent": isinstance(reason, dict) and present(reason.get("en")) and present(reason.get("ja")),
            "lastReviewedOnPresent": present(row.get("lastReviewedOn")),
            "officialUrlPresent": present(row.get("officialUrl")),
        })
    return {
        "schema": "pgextwin.step6.non-included-machine-projection/v1",
        "candidateOnly": True, "published": False,
        "sourceAnchors": SOURCES,
        "recordedClassificationCounts": record["categoryCounts"],
        "rows": projection,
    }


def verify_candidate(expected, observed):
    require(all(set(row) == FIELDS for row in observed["rows"]), "projection row fields differ")
    unique_rows(observed["rows"])
    require(observed == expected, "projection differs from fixed public inputs")


def rejection_tests(expected):
    mutants = []
    changed = copy.deepcopy(expected)
    next(r for r in changed["rows"] if r["id"] == "pgagent")["classification"] = "in-progress"
    mutants.append(changed)
    changed = copy.deepcopy(expected)
    changed["rows"].append(copy.deepcopy(changed["rows"][0]))
    mutants.append(changed)
    changed = copy.deepcopy(expected)
    changed["rows"][0]["reasonPresent"] = False
    mutants.append(changed)
    changed = copy.deepcopy(expected)
    changed["rows"][0]["reason"] = "unexpected fixture field"
    mutants.append(changed)
    changed = copy.deepcopy(expected)
    changed["sourceAnchors"]["catalog"]["blob"] = "0" * 40
    mutants.append(changed)
    for mutant in mutants:
        try:
            verify_candidate(expected, mutant)
        except ValueError:
            continue
        raise ValueError("invalid projection accepted")
    return len(mutants)


def main():
    p = argparse.ArgumentParser()
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fetch", action="store_true", help="read fixed public GitHub source blobs")
    mode.add_argument("--source-dir", type=Path, help="local fixed blobs named by source key")
    p.add_argument("--candidate", type=Path, default=Path(__file__).with_name("projection.json"))
    args = p.parse_args()
    expected = build_projection(load_sources(args.source_dir, args.fetch))
    observed = json.loads(args.candidate.read_bytes())
    verify_candidate(expected, observed)
    rejected = rejection_tests(expected)
    print(json.dumps({
        "status": "PASS", "sourceBlobs": len(SOURCES), "rows": len(observed["rows"]),
        "recordedClassificationCounts": observed["recordedClassificationCounts"],
        "projectedCounts": dict(Counter(x["classification"] or "null" for x in observed["rows"])),
        "presentCounts": {k: sum(row[k] for row in observed["rows"]) for k in sorted(FIELDS - {"id", "classification"})},
        "invalidProjectionsRejected": rejected,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
