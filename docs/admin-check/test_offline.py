import json
import re
from pathlib import Path

data = json.loads(Path(__file__).with_name("check.json").read_text())
assert set(data) == {"org", "apps", "targets", "build", "catalog"}
assert data["org"] == dict.fromkeys([
    "permissions", "permissions/workflow", "permissions/selected-actions",
    "secrets", "variables"
], 403)
assert len(data["apps"]) == 10
assert all(entry == ["selected", 403] for entry in data["apps"].values())
assert data["targets"] == ["build", "catalog"] + [
    f"pgextwin-{name}-staging" for name in ("build", "catalog", "profile", "site")
]


def counts(scope):
    assert set(scope) == {"secrets", "variables"}
    for names in scope.values():
        assert names == sorted(set(names))
        assert all(re.fullmatch("[A-Z_][A-Z_0-9]*", name) for name in names)
    return tuple(len(scope[key]) for key in ("secrets", "variables"))


for repo, expected, env_counts in [
    ("build", (1, 2), [(1, 0)] * 4 + [(1, 2)]),
    ("catalog", (1, 3), [(0, 0)] * 2),
]:
    scope = data[repo].copy()
    environments = scope.pop("environments")
    assert counts(scope) == expected
    assert sorted(map(counts, environments.values())) == env_counts
print("PASS organization, installations, build, catalog")
