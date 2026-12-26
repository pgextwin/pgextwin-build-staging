import hashlib
import json
from pathlib import Path
import sys
from collections import Counter
import subprocess
HERE = Path(__file__).resolve().parent
HEAD = '095ebfc6f48b97d6163b190e1e4e95f8feb2608f'
WF = '.github/workflows/single-slot-final.yml'
KEYS = ('common_candidate_files_sha256 expected_sdk_bytes expected_sdk_sha256 '
        'extension extension_tree_sha256 manifest_sha256 pg_major pg_version '
        'recipe_path reviewed_public_delivery_blob_refs slot_key source_identity').split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def audit(root, packs):
    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', '-C', root, *args]).decode().strip()

    assert git('rev-parse', 'HEAD') == HEAD and not git('status', '--porcelain')
    meta = root / 'metadata/final-private-prep'
    plan = (meta / 'slot-plan.json').read_bytes()
    obj = json.loads(plan)
    order = obj['actions'] + obj['otherSlots']
    slots = {x['slot_key']: i for i, x in enumerate(order, 1)}
    index = (meta / 'effective-recipes.json').read_bytes()
    data = json.loads(index)
    recipes = {x['slot_key']: x for x in data['slots']}
    assert len(order) == len(slots) == len(data['slots']) == 296 and slots.keys() == recipes.keys()
    shared = data['sourceFilesShared']
    for path, spec in shared.items():
        assert sha((root / path).read_bytes()) == spec['sha256']
    wf = (root / WF).read_bytes()
    git_blob = git("rev-parse", "HEAD:" + WF)
    lines = wf.decode().splitlines()
    assert lines[20].strip() == 'options: [build_compare, runtime_witness]'
    ref = 'refs/heads/candidate/final-296-v1'
    assert 'candidate/final-296-v1' in lines[5]
    seen, total, counts = Counter(), Counter(), {}
    failures = {k: [] for k in ('recipe', 'manifest', 'expected_commit', 'workflow', 'ref')}
    bad, projections, operators = [], [], Counter()
    for pr, src in json.loads((HERE / 'sources.json').read_text()).items():
        raw = (packs / pr).read_bytes()
        assert sha(raw) == src['sha256']
        notice = pr == '1068'
        if notice:
            doc = json.loads(raw)
            assert doc['frozenRoot']['privateIndexSha256'] == sha(index)
            rows = doc['slots']
        else:
            rows = list(map(json.loads, raw.splitlines()))
        pg = Counter(str(x['pgMajor']) for x in rows)
        total.update(pg)
        counts[pr] = dict(rows=len(rows), pg=pg)
        for x in rows:
            s = x['slot']
            seen[s] += 1
            if s not in slots:
                continue
            i = slots[s]
            r = recipes[s]
            assert s == f"{x['extension']}|{x['pgMajor']}" and x['pgVersion'] == r['pg_version']
            assert digest(shared) == r['common_candidate_files_sha256']
            target = doc['target'] if notice else x['dispatchTarget']
            assert target['repository'] == 'pgextwin/private-prep'
            if notice:
                assert x['recipeIndexSlot'] == s
                projected = x['knownProjectedRecipeSha256']
                if projected:
                    projections.append(s)
                recipe = projected or r['effective_recipe_sha256']
                manifest = r['manifest_sha256']
                workflow_ok = target['workflow'] == Path(WF).name
                assert 'operatorSuppliedAtDispatch' not in x
                operators['absent'] += 1
            else:
                assert x['ordinalIn296Plan'] == i and target['slot'] == s
                p = x['frozenRecipeAndSourcePins']
                assert p['effectiveRecipesIndexSha256'] == sha(index) and p['recipePath'] == r['recipe_path']
                recipe, manifest = p['effectiveRecipeSha256'], p['manifestSha256']
                workflow_ok = (target['workflowPath'] == WF and target['workflowRawSha256'] == sha(wf)
                               and target['workflowGitBlob'] == git_blob)
                op = x['operatorSuppliedAtDispatch']
                assert set(op) == {'requiredLocalInputs', 'fabricated', 'private_input_envelope', 'sdk_preflight'}
                operators['present'] += 1
                operators['fabricated'] += op['fabricated'] is not False
                operators['envelope'] += op['private_input_envelope'] is not None
                operators['preflight'] += op['sdk_preflight'] is not None
            for section in (x, target):
                for key, value in section.items():
                    if 'approv' in key.lower():
                        operators['approved'] += value not in (None, False)
                    if key in ('private_input_envelope', 'sdk_preflight', 'fabricated'):
                        assert value is None or value is False
            checks = dict(recipe=recipe == r['effective_recipe_sha256'] == digest({k: r[k] for k in KEYS}),
                          manifest=manifest == r['manifest_sha256'] == sha((root / 'build' / r['recipe_path']).read_bytes()),
                          expected_commit=target['expected_commit'] == HEAD, workflow=workflow_ok,
                          ref=target['ref'] == ref)
            for key, ok in checks.items():
                if not ok:
                    failures[key].append(s)
            bridge = order[i-1].get('kind') == 'BRIDGE_WITNESS'
            if bridge:
                for line in (lines[35], lines[44]):
                    assert f"inputs.slot == '{s}'" in line.split("inputs.mode == 'runtime_witness' &&")[1]
            required = 'runtime_witness' if bridge else 'build_compare'
            if target['mode'] != required:
                bad.append(dict(pr=pr, ordinal=i, slot=s, claimed=target['mode'], required=required))
    operators.setdefault('approved', 0)
    return dict(head=HEAD, plan=sha(plan), index=sha(index), workflow=sha(wf), packs=counts, pg=total,
                rows=sum(seen.values()), covered=len(slots.keys() & seen.keys()),
                missing=sorted(slots.keys()-seen.keys()), extra=sorted(seen.keys()-slots.keys()),
                duplicate=sorted(s for s in seen if seen[s]>1), mismatches=failures,
                verified={k: len(seen)-len(v) for k,v in failures.items()},
                projected=projections, operators=operators, mode_valid=sum(seen.values())-len(bad)), bad


if __name__ == '__main__':
    assert __debug__
    result = audit(*map(Path, sys.argv[1:]))
    for name, value in zip(('summary.json', 'invalid.json'), result):
        assert json.loads((HERE / name).read_text()) == value, name
    print('PASS 296')
