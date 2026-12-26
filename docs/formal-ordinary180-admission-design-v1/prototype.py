"""Static projection only. Trusted local checkouts, no network or private inputs."""
import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

DESIGN = json.loads(Path(__file__).with_name('design.json').read_bytes())
S = Path('scripts/final-private-prep')


def load(path):
    return SimpleNamespace(**runpy.run_path(str(path)))


def project(x, group, helper, intake, frozen, plan, specs, root, tree):
    s = x['slot']
    target = x['dispatchTarget']
    pins = x['frozenRecipeAndSourcePins']
    q, need = frozen.q, frozen.need
    route = intake.route(s)
    need(s in intake.SAME_RUN_SLOTS and s not in intake.RECORD_SLOTS
         and route == helper.route(s) and route['mode'] == group['slots'][s],
         'historical selector')
    row = helper.slot_row(plan, specs, s, tree)
    e = row['sdk_expected']
    need(row['kind'] == 'BUILD_COMPARE' and row['planned_scope'] == target['planned_scope']
         and route['sdk_sha256'] == e['sha256'] == x['sdkExpected']['sha256']
         and e['bytes'] == x['sdkExpected']['bytes'], 'scope/SDK')
    raw = (root / DESIGN['common']['workflow']).read_bytes()
    need(target['workflowPath'] == DESIGN['common']['workflow']
         and target['workflowRawSha256'] == q.sha(raw)
         and target['workflowGitBlob'] == q.blob(raw)
         and target['mode'] == 'build_compare'
         and b'options: [build_compare, runtime_witness]' in raw, 'workflow')
    # prepare-seq1-dispatch.make_frame static fields only.
    head = target['expected_commit']
    frame = dict(schema='pgextwin.final-candidate-private-frame/v1', slot_key=s,
                 scope=row['planned_scope'], mode=row['kind'], source_intake_mode=route['mode'],
                 candidate_source_head=head, effective_recipe_sha256=pins['effectiveRecipeSha256'],
                 extension_upstream_commit=route['source_commit'],
                 sdk=dict(sha256=e['sha256'], bytes=e['bytes'], entry_count=e['entryCount'],
                          actual_intake_receipt_sha256=None,
                          source='PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET'),
                 actual_source_archive_or_checkout_receipt_sha256=None,
                 actual_toolchain_receipt_sha256=None, actual_notice_input_roster_sha256=None,
                 toolchain_observation='MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN',
                 host=dict(windows_x64=None, private_transport_receipt_sha256=None,
                           input_transport_mode='PRIVATE_WORKFLOW_DISPATCH_EVENT',
                           approved_isolation_preflight_sha256=None),
                 workflow=dict(repository_visibility=None, repository_id=None, repository=None,
                               path=target['workflowPath'], ref=target['ref'], head=head,
                               reviewed_workflow_git_blob=q.blob(raw),
                               reviewed_workflow_raw_sha256=q.sha(raw),
                               verified_dispatch_input_names=['expected_commit', 'slot', 'mode',
                                                              'sdk_preflight', 'allow_pinned_get',
                                                              'private_input_envelope'],
                               one_slot_no_matrix=True, guards_independently_reviewed=None,
                               private_output_only=True, no_formal_finalize_sign_release=True),
                 provider_inputs=[], live_preflight_record=None)
    if s in intake.BRIDGE_SOURCE_SLOTS:
        frame['planned_source_descriptor_sha256'] = None
    if group['pr'] == 920:
        frame['pg_core_source'] = dict(helper.core_pin(s), receipt_sha256=None,
                                       trusted_local_intake_wired=None)
    if s == 'pllua|16':
        frame['planned_lua_archive'] = helper.LUA
    r = frozen.w.recipe_row(row, frame)
    need(r['manifest_sha256'] == pins['manifestSha256'] ==
         q.sha((root / 'build' / r['recipe_path']).read_bytes())
         and r['upstream_commit'] == route['source_commit'] == pins['upstreamCommit'],
         'CURRENT_RECIPE_SOURCE_IDENTITY')
    return frame


def run(root, history, inputs):
    import shutil
    import tempfile
    f = load(root / S / 'prepare-seq1-dispatch.py')
    f.current_head(DESIGN['candidate'])
    plan = f.w.fixed_plan()
    specs = f.module('host-intake-9').contract()[-1]
    raw = inputs.read_bytes()
    f.need(f.q.sha(raw) == DESIGN['inputsSha256'], '#1076 input bytes')
    rows = {x['slot']: x for x in map(json.loads, raw.splitlines())}
    for g in DESIGN['groups']:
        base = history / str(g['pr'])
        helper = load(base / g['helper'])
        intake = load(base / S / 'seq1-same-run-intake.py')
        for s in g['slots']:
            args = (rows[s], g, helper, intake, f, plan, specs, root)
            operator = dict.fromkeys(['approval', 'allow_pinned_get', 'allow_pinned_source_get',
                                      'sdk_preflight', 'private_input_envelope', *g['extraApproval']])
            record = dict(slot=s, fabricated=False, operator=operator, frame=None, failure=None)
            try:
                record['frame'] = project(*args, root)
            except ValueError as exc:
                record['failure'] = str(exc)
                if s == 'pllua|16' and str(exc) == 'EXACT_PLLUA_RECIPE_BYTES':
                    patch = load(base / S / 'apply-pllua-private-local-original.py')
                    with tempfile.TemporaryDirectory() as tmp:
                        tree = Path(tmp)
                        rel = patch.REL
                        shutil.copytree(root / rel.parent, tree / rel.parent)
                        adapter = tree / rel
                        adapter.write_bytes(patch.splice(adapter.read_bytes()))
                        record['adapterSha256'] = f.q.sha(adapter.read_bytes())
                        record['unboundReplayOnly'] = project(*args, tree)
            yield record


if __name__ == '__main__':
    for result in run(*(Path(p).resolve() for p in sys.argv[1:])):
        print(json.dumps(result, sort_keys=True))
