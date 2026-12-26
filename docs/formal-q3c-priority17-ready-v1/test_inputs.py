"""Offline comparison. Set CANDIDATE to the clean frozen checkout for full replay."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
HEAD = '095ebfc6f48b97d6163b190e1e4e95f8feb2608f'
WF = '.github/workflows/single-slot-final.yml'
KEYS = ('common_candidate_files_sha256 expected_sdk_bytes expected_sdk_sha256 '
        'extension extension_tree_sha256 manifest_sha256 pg_major pg_version '
        'recipe_path reviewed_public_delivery_blob_refs slot_key source_identity').split()
FILES = ['priority.jsonl']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def lines(rows):
    return b''.join(canonical(r) + b'\n' for r in rows)


def generate(root):
    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', '-C', root, *args]).strip()

    assert git('rev-parse', 'HEAD').decode() == HEAD and not git('status', '--porcelain')
    meta = root / 'metadata/final-private-prep'
    index = (meta / 'effective-recipes.json').read_bytes()
    data = json.loads(index)
    common = data['sourceFilesShared']
    for path, spec in common.items():
        assert sha((root / path).read_bytes()) == spec['sha256']
    recipes = {x['slot_key']: x for x in data['slots']}
    plan = (meta / 'slot-plan.json').read_bytes()
    obj = json.loads(plan)
    ordered = obj['actions'] + obj['otherSlots']
    assert len(ordered) == len(recipes) == 296
    prep = runpy.run_path(str(root / 'scripts/final-private-prep/prepare-seq1-dispatch.py'))
    qc = prep['module']('prepare-q3c-dispatch')
    q = qc.q
    ready, held = [], []
    for ordinal, action in enumerate(ordered, 1):
        slot = action['slot_key']
        ext, major = slot.split('|')
        if ext not in ('q3c', 'pgfr_record', 'pgfr_analyze', 'timeseries'):
            continue
        n = int(major)
        x = recipes[slot]
        assert sha(canonical({k: x[k] for k in KEYS})) == x['effective_recipe_sha256']
        assert sha(canonical(common)) == x['common_candidate_files_sha256']
        assert sha((root / 'build' / x['recipe_path']).read_bytes()) == x['manifest_sha256']
        assert x['source_identity']['commit'] == x['upstream_commit']
        if ext == 'q3c':
            _, row = qc.resolve_row(slot)
        elif ext == 'pgfr_record':
            _, row = prep['row_plan'](slot)
        else:
            mod = prep['module']('timeseries-runtime' if ext == 'timeseries' else 'analyze-runtime')
            _, row = mod.plan_row(slot)
        assert prep['w'].recipe_row(row, x) == x
        pins = dict(commonCandidateFilesSha256=sha(canonical(common)),
                    effectiveRecipesIndexSha256=sha(index), slotPlanSha256=sha(plan),
                    effectiveRecipeSha256=x['effective_recipe_sha256'],
                    extensionTreeSha256=x['extension_tree_sha256'], recipePath=x['recipe_path'],
                    manifestSha256=x['manifest_sha256'], upstreamCommit=x['upstream_commit'],
                    upstreamRef=x['upstream_ref'])
        rec = dict(schema='pgextwin.formal-q3c-priority17/v1', candidate=HEAD,
                   ordinalIn296Plan=ordinal, slot=slot, extension=ext, pgMajor=n,
                   pgVersion=x['pg_version'], frozenRecipeAndSourcePins=pins,
                   formalBindingCount=0, approved=False, fabricated=False,
                   operatorSuppliedAtDispatch=dict(live_preflight=None, genuine_approval=None,
                       sdk_preflight=None, private_input_envelope=None, allow_pinned_get=None,
                       reviewed_control_lock=None, fabricated=False, approved=False))
        if ext == 'q3c':
            sdk = next(a['sdk_expected'] for a in obj['actions'] if a['pg_major']==n)
            assert sdk['sha256'] == x['expected_sdk_sha256'] and sdk['bytes'] == x['expected_sdk_bytes']
            assert q.COMMIT == x['upstream_commit']
            rec.update(verdict='READY_FROZEN_095EBFC6_DIRECT_INPUT_ONLY',
                dispatchTarget=dict(repository='pgextwin/private-prep', ref='refs/heads/candidate/final-296-v1',
                    workflowPath=WF, workflowRawSha256=sha((root / WF).read_bytes()),
                    workflowGitBlob=git('rev-parse', 'HEAD:' + WF).decode(), expected_commit=HEAD,
                    slot=slot, planned_scope=row['planned_scope'], mode='build_compare', source_intake_mode=q.MODE),
                sdkExpected=dict(key='sdk:'+major, url=q.SDK_ORIGINS[n],
                                 **{k: sdk[k] for k in ('version','bytes','sha256','entryCount')}),
                sourceUrl=q.SOURCE, plannedSourceReferenceSha256=sha(lines([q.make_source_reference(root)])),
                noticeInputRosterSha256=sha(lines([q.make_notice_reference(root, slot, HEAD)])),
                candidateControlRosterSha256=sha((meta/'q3c-control-roster-candidate.json').read_bytes()),
                dispatchRequirements=['reviewed control lock', 'GPL corresponding-source ZIP',
                                      'same-build DLL byte join', 'fresh live preflight', 'genuine slot approval',
                                      'SDK and isolation receipts', 'pinned GET consent'],
                requiredEnvelopeMembers=sorted(q.FIELDS))
            ready.append(rec)
            continue
        groups = [('provider', 'producer')]
        if ext == 'pgfr_analyze':
            groups.append(('record-output', 'record'))
        if ext == 'timeseries':
            groups = [('cron', 'cron'), ('partman', 'partman')]
        fields = (prep['q'].fields_for(slot) if ext == 'pgfr_record'
                  else {'receipts/'+k+'.json' for k in mod.RECEIPTS})
        missing = []
        for dep, (desc, prefix) in zip(row['depends_on_provider_slots'], groups, strict=True):
            names = ['receipts/'+k+'.json' for k in (desc, prefix+'-frame', prefix+'-approval')]
            assert set(names) <= set(fields)
            missing.append(dict(provider=dep, descriptorFor=('pgfr_record|'+major if desc=='provider' else slot),
                                missingReceipts=names, actualProviderArtifactVerified=False))
        rec.update(verdict='HOLD_PROVIDER_EVIDENCE', evidenceComplete=False,
                   available=['frozen plan', 'effective recipe', 'manifest', 'provider contract'],
                   missingByProvider=missing, policyARequired=ext=='timeseries')
        held.append(rec)
    return ready, held


class Inputs(unittest.TestCase):
    def test_snapshot(self):
        summary = json.loads((HERE/'summary.json').read_bytes())
        ready = summary['q3cChecks']
        held = list(map(json.loads, (HERE/FILES[0]).read_bytes().splitlines()))
        self.assertEqual([r['ordinalIn296Plan'] for r in ready], list(range(290,295)))
        self.assertEqual([r['ordinalIn296Plan'] for r in held], [20,21,22,23,*range(38,46)])
        self.assertEqual([r['pgMajor'] for r in ready+held], list(range(15,20))+[16,15,17,18]*3)
        self.assertEqual(summary['partition'], dict(makeFrame=104, ordinary=180, priority=12))
        self.assertEqual(sum(summary['partition'].values()), 296)
        for f in FILES:
            self.assertEqual(sha((HERE/f).read_bytes()), summary['sha256'][f])
        for r in held:
            self.assertEqual(r['candidate'], HEAD)
            self.assertFalse(any(r['operatorSuppliedAtDispatch'].values()))
            self.assertFalse(r['approved'] or r['fabricated'] or r['formalBindingCount'])
        self.assertEqual(sum(len(r['missingByProvider']) for r in held), 20)
        self.assertFalse(any(r['evidenceComplete'] for r in held))

    @unittest.skipUnless(os.getenv('CANDIDATE'), 'requires frozen candidate checkout')
    def test_candidate(self):
        root = Path(os.environ['CANDIDATE']).resolve()
        ready, held = generate(root)
        summary = json.loads((HERE/'summary.json').read_bytes())
        self.assertEqual(sha(lines(ready)), summary['q3cLocalReplaySha256'])
        self.assertEqual(lines(held), (HERE/'priority.jsonl').read_bytes())
        self.assertIn('options: [build_compare, runtime_witness]', (root/WF).read_text())
        if os.getenv('PACK1079'):
            raw = Path(os.environ['PACK1079']).read_bytes()
            self.assertEqual(sha(raw), summary['pack1079Sha256'])
            pack = {r['slot']: r for r in map(json.loads, raw.splitlines())}
            for r in ready + held:
                other = pack[r['slot']]
                for key in ('ordinalIn296Plan', 'pgVersion', 'frozenRecipeAndSourcePins'):
                    self.assertEqual(r[key], other[key])
                target = other['dispatchTarget']
                self.assertEqual(target['expected_commit'], HEAD)
                if r in ready:
                    for k, v in target.items():
                        self.assertEqual(r['dispatchTarget'][k], v)
                elif r['extension'] != 'pgfr_record':
                    self.assertEqual(target['mode'], 'bridge_witness')


if __name__ == '__main__':
    unittest.main()
