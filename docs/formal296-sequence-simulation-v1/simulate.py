"""Offline snapshot replay. No execution or approval output."""
import csv
import graphlib
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O")

HEADS = {
    1082: "016cce3ce28cdfeb732ee4ce2c4e6155721ec0b6",
    1083: "3189d5d98cc13d4013b2cd28d36758758b47b95a",
    1084: "01e114b60868bb1c32191e92e540645c4cb5fe8f",
    1085: "8692b4ec8698b7657b8460638618d41709d3f15a",
    1086: "a65b53be8d736c6cdb82c847b1fca26194c8dc25",
    1087: "70d4cbf4057613ed3d848c4dc4e1c26c605400b8",
    1088: "8817f6f075b30d2a66b0cd05b73bee7327af213e",
    1089: "ea3a931bc51161757f00ae632f1c192d867c7a78",
    1090: "66642325da6656ee16a318f61dad06f7b587c00b",
    1091: "4fb660fda51f1d50d0ae83cffbda55622ba1dc37",
}
HERE = Path(__file__).resolve().parent


def keyed(rows):
    out = {r['slot']: r for r in rows}
    assert len(out) == len(rows)
    return out


def verify_order(order, roots, edges):
    position = dict.fromkeys(roots, -1)
    assert len(set(order)) == len(order) and not set(order).intersection(roots)
    position.update({s: i for i, s in enumerate(order)})
    graph = graphlib.TopologicalSorter(dict.fromkeys(position, ()))
    for a, b in edges:
        assert a in position and b in position
        graph.add(b, a)
    assert set(graph.static_order()) == set(position)
    assert all(position[a] < position[b] for a, b in edges)


def replay(root, repo, tmp):
    def git(*args):
        return subprocess.check_output(['git', '-c', 'protocol.allow=never', '-C', repo, *args])

    def read(n, suffix):
        h = HEADS[n]
        paths = git('diff', '--name-only', h+'^', h).decode().splitlines()
        path, = [p for p in paths if p.endswith(suffix)]
        return git('show', h+':'+path)

    def rows(n):
        return list(map(json.loads, read(n, '.jsonl').splitlines()))

    # Pinned #1083 audit checks the four original packs against the checkout.
    import importlib.util
    for name in ['test_audit.py', 'sources.json']:
        (tmp/name).write_bytes(read(1083, name))
    spec = importlib.util.spec_from_file_location('audit', tmp/'test_audit.py')
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    sources = json.loads((tmp/'sources.json').read_bytes())
    material = {}
    for pr, src in sources.items():
        raw = git('show', src['head']+':'+src['path'])
        (tmp/pr).write_bytes(raw)
        if pr != '1068':
            material.update(keyed(list(map(json.loads, raw.splitlines()))))
    summary, bad = audit.audit(root, tmp)
    assert summary == json.loads(read(1083, 'summary.json'))
    corrected = keyed(rows(1089))
    assert corrected.keys() == keyed(bad).keys()
    notice = keyed(json.loads(read(1091, 'determination.json'))['slots'])
    ready = keyed(rows(1084))
    assert notice.keys() == ready.keys()
    material.update(ready)
    material.update(corrected)
    ordinary = {s for g in json.loads(read(1085, 'design.json'))['groups']
                if g['helper'] and g['selectors'] for s in g['slots']}
    priority = keyed(json.loads(read(1089, 'design.json'))['slots'])
    catalog = keyed(rows(1087))
    packet = json.loads(read(1088, 'packet.json'))
    migration = json.loads(read(1090, 'plan.json'))
    assert packet['candidateHead'] == migration['frozen'] == audit.HEAD
    assert packet['formalBindingCount'] == migration['real_ids'] == 0
    meta = root/'metadata/final-private-prep'
    plan = json.loads((meta/'slot-plan.json').read_bytes())
    recipes = {r['slot_key']: r for r in json.loads((meta/'effective-recipes.json').read_bytes())['slots']}
    roster = [r['slot_key'] for r in plan['actions'] + plan['otherSlots']]
    seq = keyed(list(csv.DictReader(read(1086, '.csv').decode().splitlines())))
    assert seq.keys() == catalog.keys() == material.keys() == set(roster)
    assert ordinary == {s for s, r in seq.items() if r['input_pr'] == '1076'}
    assert set(notice) == {s for s, r in seq.items() if r['input_pr'] == '1068'}

    providers = {(a, r['slot_key']) for r in plan['actions'] for a in r['depends_on_provider_slots']}
    sdk = {('sdk:'+str(r['pg_major']), r['slot_key']) for r in plan['actions'] if r['selected_SDK_edge']}
    assert providers == {(a, s) for s, r in seq.items() for a in r['dependencies'].split(';') if a}
    assert providers == {(d['provider'], s) for s, r in priority.items() for d in r['missingByProvider']}
    assert set(priority) == {b for a, b in providers}
    assert sdk == {('sdk:'+s.split('|')[1], s) for s, r in seq.items() if r['sdk_member_edge_selected']=='true'}
    bridge = rows(1082)
    assert len(bridge) == len(providers | sdk)
    assert providers | sdk == {(r['dependencyKey'], r['consumerSlot']) for r in bridge}
    for r in bridge:
        a, b = r['dependencyKey'], r['consumerSlot']
        assert r['consumerFrozenRecipeSha256'] == recipes[b]['effective_recipe_sha256']
        if (a, b) in providers:
            assert r['providerFrozenRecipeSha256'] == recipes[a]['effective_recipe_sha256']
        else:
            assert r['expectedSdkSha256'] == recipes[b]['expected_sdk_sha256']
    proof = {('notice:'+s, s) for s in notice}
    edges = sorted(providers | sdk | proof)
    verify_order(list(seq), {a for a, b in sdk | proof}, edges)

    result = []
    for i, (s, r) in enumerate(seq.items(), 1):
        assert int(r['execution_review_order']) == i and roster[int(r['canonical_ordinal'])-1] == s
        assert sources[r['input_pr']]['head'] == r['input_head']
        x = material[s]
        t = x['dispatchTarget']
        mode = t['mode']
        assert mode == r['workflow_mode_if_admitted'] == ('runtime_witness' if s in corrected else 'build_compare')
        assert t['expected_commit'] == audit.HEAD and t['slot'] == s
        assert t["workflowRawSha256"] == summary["workflow"] and t["workflowPath"] == audit.WF
        assert t["ref"] == "refs/heads/candidate/final-296-v1"
        assert t['planned_scope'] == r['scope'] and r['scope']
        rec = recipes[s]
        for pins in [x['frozenRecipeAndSourcePins'], catalog[s]['frozen095ebfc6Pins']]:
            assert pins['effectiveRecipeSha256'] == rec['effective_recipe_sha256']
            assert pins['manifestSha256'] == rec['manifest_sha256']
        op = x['operatorSuppliedAtDispatch']
        approved = bool(x.get('approved') or op.get('genuine_approval') or op.get('approved'))
        envelope = op['private_input_envelope'] is not None
        evidence = bool(x['formalBindingCount'] or catalog[s]['formalCatalogIncluded'])
        assert not (approved or envelope or evidence or op['fabricated'])
        blocks = []
        if s in priority:
            assert priority[s]['consumerScope'] == r['scope']
            assert all(d["missingReceipts"] and not d["actualProviderArtifactVerified"]
                       for d in priority[s]["missingByProvider"])
            if not priority[s]['evidenceComplete']:
                blocks.append('priority')
        if s in notice:
            n = notice[s]
            assert n['recipeSha256'] == rec['effective_recipe_sha256']
            if n['formalProducerReceipt'] == 'missing' or n['productionFinalNoticeProof'] == 'missing':
                blocks.append('notice')
        if s in ordinary and r['status'].startswith('HOLD_FROZEN_SELECTOR'):
            blocks.append('ordinary')
        key = audit.digest([audit.HEAD, t['workflowPath'], s, mode, r['scope'], rec['effective_recipe_sha256']])
        result.append(dict(slot=s, key=key, mode=mode, scope=r['scope'], modeValid=True,
                           recipeBound=True, manifestBound=True, designRoute=True,
                           genuineFormalEvidence=evidence, approval=approved, envelope=envelope,
                           diagnosticOnly=bool(r["known_completed_same_mode"] or "runtime_witness completed" in r["followup"]),
                           noticeHold=notice[s]["holdClass"] if s in notice else None,
                           review=r['status'], prior=r['known_completed_same_mode'], followup=r['followup'],
                           requirements=[a for a, b in edges if b == s], blockers=blocks,
                           first=blocks[0] if blocks else 'simulation-pass'))
    unique = len({x['key'] for x in result})
    assert unique == len(result) == 296
    counts = Counter(x['first'] for x in result)
    return dict(fixture=True, dispatch=False, frozen=audit.HEAD, inputs=HEADS,
                verifiedEdges=len(edges), edges=edges, uniqueKeys=unique, counts=counts,
                blocked=sum(bool(x['blockers']) for x in result),
                inclusive=Counter(b for x in result for b in x['blockers']), slots=result)


def run():
    with tempfile.TemporaryDirectory() as temp:
        return replay(Path(sys.argv[1]), Path(sys.argv[2]), Path(temp))


if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
