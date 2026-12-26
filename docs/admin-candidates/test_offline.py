import json
from pathlib import Path

d = json.loads(Path(__file__).with_name("manifest.json").read_text())
assert set(d) == {"utc", "org", "repositories", "apps", "http"}
assert d["org"] == {"variables": None, "secrets": None}
repos = d["repositories"]
assert len(repos) == len({r["id"] for r in repos.values()}) == 8
assert repos["build-clean-candidate"]["id"] == 1512723678
assert repos["catalog-clean-candidate"]["id"] == 1512723737
org = "orgs/pgextwin/"
expected = {org + "installations": 200}
for suffix in ("permissions", "permissions/workflow", "permissions/selected-actions",
               "secrets", "variables"):
    expected[org + "actions/" + suffix] = 403

names = []
for repo, r in repos.items():
    assert set(r) == {"id", "environments", "secrets", "variables"}
    base = "repos/pgextwin/" + repo
    expected[base] = expected[base + "/environments"] = 200
    assert len(r["environments"]) == {"build": 5, "catalog": 2}.get(repo, 0)
    scopes = {"actions": {k: r[k] for k in ("secrets", "variables")}}
    scopes.update({"environments/" + n: v for n, v in r["environments"].items()})
    for path, scope in scopes.items():
        assert set(scope) == {"secrets", "variables"}
        for kind, items in scope.items():
            assert isinstance(items, list)
            names.extend(items)
            expected[f"{base}/{path}/{kind}"] = 200

# Only the reviewed identifiers may occur in a name inventory.
assert sorted(names) == sorted("""
CENTRAL_PUBLISHER_ISSUER_READ_TOKEN CENTRAL_PUBLISHER_K3_ISSUANCE_POLICY
PGEXTWIN_FLEET_CANDIDATE_APP_CLIENT_ID EXTERNAL_DIRECT_PROVIDER_APP_PRIVATE_KEY
FLEET_CANDIDATE_APP_PRIVATE_KEY ISSUE311_PREPARE_COORDINATOR_PRIVATE_KEY
STATE_WRITER_PRIVATE_KEY PGEXTWIN_PUBLISHER_APP_PRIVATE_KEY PGEXTWIN_PUBLISHER_APP_ID
PGEXTWIN_PUBLISHER_INSTALLATION_ID PGEXTWIN_CATALOG_PROPOSER_APP_PRIVATE_KEY
PGEXTWIN_CATALOG_AUTOMERGE_ENABLED PGEXTWIN_CATALOG_PROPOSER_APP_CLIENT_ID
PGEXTWIN_CATALOG_PROPOSER_ENABLED
""".split())
cells = []
for app in d["apps"].values():
    assert set(app) == {"installation", "mode", "assignments"}
    assert app["mode"] == "selected"
    expected[f"user/installations/{app['installation']}/repositories"] = 403
    assert app["assignments"].keys() == repos.keys()
    cells.extend(app["assignments"].values())
known = sum(type(x) is bool for x in cells)
unknown = cells.count("unknown")
assert known + unknown == len(d["apps"]) * len(repos) == 80
assert unknown == 80
assert d["http"] == expected and len(expected) == 62
assert list(expected.values()).count(200) == 47
print("PASS 62/62 endpoints, 47 readable, 15 forbidden, 0 known + 80 unknown, names only")
