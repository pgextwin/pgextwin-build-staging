"""Offline fixtures only. No artifacts, approval files, API calls or dispatch."""
import ast
import importlib.util
import inspect
import json
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("Use Python without -O")
root, audit_dir, packs, priority = map(Path, sys.argv[1:5])
here = Path(__file__).resolve().parent
base = root.resolve() / 'scripts/final-private-prep'


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


audit = module(audit_dir / 'test_audit.py')
summary, bad = audit.audit(root, packs)
assert summary == json.loads((audit_dir/'summary.json').read_bytes())
assert [v['ordinal'] for v in bad] == list(range(38, 46))
assert summary['mode_valid'] == 288 and summary['covered'] == 296
sha, head = audit.sha, audit.HEAD
assert sha(priority.read_bytes()) == '763e654c5165451a4e567bf27480b0181394bc91452b146ecb4fa11742b6836a'
slots = list(map(json.loads, priority.read_bytes().splitlines()))
meta = root/'metadata/final-private-prep'
plan = json.loads((meta/'slot-plan.json').read_bytes())
index = json.loads((meta/'effective-recipes.json').read_bytes())
recipes = {r['slot_key']: r for r in index['slots']}
actions = {r['slot_key']: r for r in plan['actions']}
original = list(map(json.loads, (packs/'1079').read_bytes().splitlines()))
test = module(base/'test-record16-runtime.py')
b, w = test.b, test.w
ts = module(base/'timeseries-inputs.py')
an = module(base/'analyze-runtime.py')
workflow = (root/audit.WF).read_bytes()


def pins(slot):
    r = recipes[slot]
    assert audit.digest({k:r[k] for k in audit.KEYS}) == r['effective_recipe_sha256']
    assert sha((root/'build'/r['recipe_path']).read_bytes()) == r['manifest_sha256']
    facts = index['extensionPathFacts'][r['extension']]
    assert audit.digest(facts) == r['extension_tree_sha256']
    for path, fact in facts.items():
        assert sha((root/path).read_bytes()) == fact['sha256']
    return dict(commonCandidateFilesSha256=audit.digest(index['sourceFilesShared']),
                effectiveRecipeSha256=r['effective_recipe_sha256'], manifestSha256=r['manifest_sha256'],
                extensionTreeSha256=r['extension_tree_sha256'], recipePath=r['recipe_path'],
                upstreamCommit=r['upstream_commit'], upstreamRef=r['upstream_ref'],
                effectiveRecipesIndexSha256=summary['index'], slotPlanSha256=summary['plan'])


def output(name, data):
    path = here/name
    if sys.argv[5:] == ['--generate']:
        path.write_bytes(data)
    assert path.read_bytes() == data
    return path.read_bytes()


rows = []
for x in original:
    i = x['ordinalIn296Plan']
    if not 38 <= i <= 45:
        continue
    s = x['slot']
    r, action = recipes[s], actions[s]
    assert pins(s) == x['frozenRecipeAndSourcePins']
    assert x['sdkExpected'] == dict(key='sdk:'+str(r['pg_major']), bytes=r['expected_sdk_bytes'],
                                    sha256=r['expected_sdk_sha256'])
    target = x['dispatchTarget']
    assert x['planKind'] == action['kind'] == 'BRIDGE_WITNESS'
    assert action['planned_scope'] == target['planned_scope'] and target['mode'] == 'bridge_witness'
    assert x['formalBindingCount'] == 0 and x['slotClass'] == 'priority_bridge_witness_8'
    rows.append(dict(x, dispatchTarget=dict(target, mode='runtime_witness'), approved=False, fabricated=False))
assert [x['ordinalIn296Plan'] for x in rows] == list(range(38,46))
pack = output('corrected.jsonl', b''.join(b.canon(x)+b'\n' for x in rows))
overlay = {x['slot']:x for x in map(json.loads, pack.splitlines())}
assert set(overlay) == {v['slot'] for v in bad}
seen = set()
for pr in ('1068','1075','1076','1079'):
    raw = (packs/pr).read_bytes()
    for x in (json.loads(raw)['slots'] if pr=='1068' else map(json.loads,raw.splitlines())):
        s = x['slot']
        assert s not in seen
        seen.add(s)
        target = json.loads(raw)['target'] if pr=='1068' else overlay.get(s,x)['dispatchTarget']
        required = 'runtime_witness' if actions.get(s,{}).get('kind')=='BRIDGE_WITNESS' else 'build_compare'
        assert target['mode'] == required, s
assert seen == recipes.keys()
print('mode 288 -> 296/296')


def fields(fn):
    # Extract the exact returned descriptor keys from the frozen constructor.
    node = ast.parse(inspect.getsource(fn)).body[0].body[-1].value
    return sorted(k.value for k in node.keys)


contracts = {}

def fixture(slot, edge, cron):
    provider = edge['provider']
    record = provider.startswith('pgfr_record|')
    timeseries = slot.startswith('timeseries|')
    if timeseries:
        _, _, ids, count = ts.fixed_provider(root, slot, provider)
    else:
        ids = an.PAIRS['pgfr_analyze|'+slot.split('|')[1]][int(record)]
        count = 10
    p, _, f, a, dg, rt = test.t.fixture(provider)
    row = actions[provider]
    f.update(fixture=True, candidate_source_head=head, effective_recipe_sha256=pins(provider)['effectiveRecipeSha256'],
             actual_source_archive_or_checkout_receipt_sha256=None, planned_source_descriptor_sha256=dg)
    f['workflow'].update(head=head, reviewed_workflow_raw_sha256=sha(workflow),
                         reviewed_workflow_git_blob=test.t.q.blob(workflow))
    f['live_preflight_record']['branch_head'] = head
    f['live_preflight_record']['same_head_workflow_slot']['head'] = head
    a.update(fixture=True, workflow_head=head)
    if row['selected_SDK_edge']:
        e = row['sdk_expected']
        f['sdk'].update(selected_member_count=e['selectedPgfrMemberCount'],
                        selected_member_roster_sha256=e['selectedPgfrMemberRosterSha256'])
    if record:
        grant = test.provider_grant(cron)
        f.update(provider_inputs=[cron], actual_provider_descriptor_sha256=grant['provider_input_sha256'])
        a.update(grant)
    fr = b.canon(f)
    a['candidate_input_manifest_sha256'] = sha(fr)
    ar = b.canon(a)
    w.recipe_row(row, f)
    w.validate_single_slot_frame(plan, row, 'BUILD_COMPARE', f, sha(fr), a, sha(ar))
    d = dict(fixture=True, producer_frame_sha256=sha(fr), true_producer_approval_rehash=sha(ar),
             privately_preserved=True, producer_normal_cleanup=True, formalBindingCount=0)
    if record:
        constructor = b.record_output_reference
        src = dict(fixture=True, actualCommit=rt['source_commit'], actualGitCheckoutVerified=True,
                   plannedSourceReferenceSha256=dg)
        d.update(schema='pgextwin.bridge-first.private-record-output/v1',
                 status='ACTUAL_RECORD_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED', slot_key=provider,
                 producer_repository=ts.REPO, producer_head=head, producer_run=ids[0], producer_attempt=1,
                 producer_artifact_id=ids[1], producer_outer_bytes=2, producer_outer_sha256=dg,
                 actual_inner_bytes=1, actual_inner_sha256=dg, actual_install_roster_sha256=dg,
                 actual_producer_readback_sha256=dg, producer_effective_recipe_sha256=f['effective_recipe_sha256'],
                 prior_source_checkout_receipt=src, prior_source_checkout_receipt_sha256=sha(b.canon(src)+b'\n'),
                 notice_input_roster_sha256=dg, provider_input_sha256=grant['provider_input_sha256'],
                 actualRuntimeCertified=False)

        def verify(raw, approval=ar):
            return b.verify_record_descriptor_inputs(d,raw,approval,cron,provider)
    else:
        constructor = ts.provider_reference if timeseries else b.provider_reference
        d.update(schema='pgextwin.timeseries.actual-private-provider-input/v1' if timeseries else
                 'pgextwin.bridge-first.private-provider-input/v1',
                 status='ACTUAL_BUILD_PROVIDER_INPUT_NOT_RUNTIME_CERTIFIED', provider_slot_key=provider,
                 consumer_slot_key=edge['descriptorFor'], provider_repository=ts.REPO, provider_head=head,
                 provider_run=ids[0], provider_attempt=1, provider_artifact_id=ids[1], provider_outer_bytes=2,
                 provider_outer_sha256=dg, actual_final_inner_bytes=1, actual_final_inner_sha256=dg,
                 actual_final_install_roster_sha256=dg, provider_install_member_count=count,
                 producer_readback_sha256=dg, provider_runtime_certified=False, actualFinalBridgeBinding=False)

        def verify(raw, approval=ar):
            if timeseries:
                return ts.verify_provider_descriptor(root,slot,d,raw,approval)
            return b.verify_provider_descriptor_inputs(d,raw,approval,edge['descriptorFor'])
    assert sorted(set(d)-{'fixture'}) == fields(constructor)
    assert verify(fr) == d
    test.reject(lambda: verify(fr+b' '), 'altered frame accepted')
    test.reject(lambda: verify(fr, ar+b' '), 'altered approval accepted')
    key = provider.split('|')[0]
    shape = dict(frame=sorted(set(f)-{'fixture'}), workflow=sorted(f['workflow']),
                 sdk=sorted(f['sdk']), approval=sorted(set(a)-{'fixture'}))
    assert contracts.setdefault(key, shape) == shape
    edge.update(producerJob='provider-diagnostic' if record else 'diagnostic',
                producerPins=pins(provider), producerScope=row['planned_scope'],
                descriptorSchema=d['schema'], constructor=Path(inspect.getfile(constructor)).name+'.'+constructor.__name__)
    return d


assert [x['ordinalIn296Plan'] for x in slots] == [*range(20,24),*range(38,46)]
for x in slots:
    s = x['slot']
    assert pins(s) == x['frozenRecipeAndSourcePins']
    x.update(consumerJob='provider-diagnostic', consumerScope=actions[s]['planned_scope'],
             inputMode='build_compare' if s.startswith('pgfr_record|') else 'runtime_witness')
    cron = None
    for edge in x['missingByProvider']:
        desc = fixture(s, edge, cron)
        if cron is None:
            cron = desc
    print(s, 'fixture PASS')
design = dict(producerFixtureFields=contracts, head=head, workflow=audit.WF, producerMode='build_compare', evidenceComplete=0,
              descriptorFields={fn.__module__+'.'+fn.__name__:fields(fn) for fn in
                                (b.provider_reference,b.record_output_reference,ts.provider_reference)}, slots=slots)
output('design.json', json.dumps(design,sort_keys=True,indent=2).encode()+b'\n')
