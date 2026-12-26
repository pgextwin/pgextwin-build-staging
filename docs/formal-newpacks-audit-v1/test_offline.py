"""Replay trusted local snapshots only. No network or workflow calls."""
import hashlib
import json
import re
import runpy
import sys
from collections import Counter
from pathlib import Path

root, frozen, history, inputs = map(Path, sys.argv[1:])
def file(n, pattern):
    p, = (root / str(n)).glob(pattern)
    return p

def read(p):
    return json.loads(p.read_bytes())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rows(n):
    return [json.loads(line) for line in file(n, '*.jsonl').read_bytes().splitlines()]

def unique(items):
    items = list(items)
    assert len(items) == len(set(items))
    return set(items)

def verdict(count, status='sustained', **details):
    return dict(verified=count, denominator=count, verdict=status,
                changesSimulation=False, **details)

out = dict(sources={}, packs={})
for n in (1077, 1092, 1093, 1094, 1095, 1096):
    m = read(file(n, 'meta'))
    out['sources'][str(n)] = dict(head=m['headRefOid'], files={
        f['path']: sha(file(n, Path(f['path']).name)) for f in m['files']})
plan = frozen / 'metadata/final-private-prep/slot-plan.json'
routes = read(file(1077, 'routes.json'))
assert sha(plan) == routes['planSha256']
out.update(planSha256=sha(plan), frozen=routes['candidate'])
p = read(plan)
roster = p['actions'] + p['otherSlots']
slots = unique(x['slot_key'] for x in roster)
sim = read(file(1095, 'result.json'))
assert len(slots) == 296 and unique(x['slot'] for x in sim['slots']) == slots
classes = {x['slot']: x['first'] for x in sim['slots']}
for x in sim['slots']:
    assert x['blockers'] == ([] if x['first']=='simulation-pass' else [x['first']])
    assert not any(x[k] for k in ('approval','envelope','genuineFormalEvidence'))
counts = Counter(classes.values())
assert counts == sim['counts'] == dict(priority=12, notice=83, ordinary=180, **{'simulation-pass':21})
out['baseline'] = dict(classes=counts, overlap=0, blocked=len(slots)-counts['simulation-pass'])
packs = out['packs']

a = rows(1092)
assert len(a) == 79
unique(x['rowId'] for x in a)
unique((x['category'], x['upstreamRepoUrl'].lower()) for x in a)
assert all(x['sent'] is False and x['approved'] is False and
           x['approvalReadiness']=='APPROVAL_READY' for x in a)
dest = Counter(x['destinationUrl'].lower().rstrip('/') for x in a if x['destinationUrl'])
assert Counter(dest.values()) == {1:38, 2:20}
assert [x['channelType'] for x in a if not x['destinationUrl']] == ['NONE_ARCHIVED_READ_ONLY']
signed = sum(bool(re.search(r'(?m)^[A-Z][a-z]+ [A-Z][a-z]+ \(pgextwin\)', x['bodyEn'])) for x in a)
assert signed == 11
assert not re.search(rb'[\w.+-]+@[\w.-]+\.[a-zA-Z]+', file(1092,'*.jsonl').read_bytes())
extensions = {e for x in a for e in x['extensions']}
packs['1092'] = verdict(len(a), 'corrected', sent=0, namedSenderRows=signed,
    uniqueNonemptyDestinations=len(dest), repeatedPairs=20, archivedWithoutDestination=1,
    repositories=len({x['upstreamRepoUrl'].lower() for x in a}),
    extensionOnlyOverlap=Counter(classes[s] for s in slots if s.split('|')[0] in extensions))

seo = read(file(1093,'inputs.json'))
c = seo['channels']
assert set(c) == set('search bing analytics winget scoop awesome'.split())
assert all(x['owner'] is True for x in c.values())
s = seo['snapshot']
assert s['external'] == s['formal'] == s['upstream'] == 0
assert '外部実施は0件' in file(1093,'README.md').read_text()
assert s['extensions'] == len({x['extension'] for x in roster}) == 63
assert s['combinations'] == len(slots) and s['frozen'] == routes['candidate'][:8]
tokens = re.findall(r'{{(\w+)}}', json.dumps([seo['identity'], c]))
assert set(tokens) == set(seo['bindings']) and len(tokens)==29
assert c['search']['property']==c['bing']['property']==c['analytics']['url']=='{{SITE}}'
assert c['search']['sitemap']==c['bing']['sitemap']=='{{SITE}}sitemap.xml'
assert c['analytics']['measurementId']=='{{GA_ID}}'
w = c['winget']['files']
m = c['scoop']['manifest']
assert len(w)==3 and all(x['PackageIdentifier']=='pgextwin.pgextwin' and
    x['PackageVersion']==m['version']=='{{VERSION}}' for x in w.values())
i = w['pgextwin.pgextwin.installer.yaml']['Installers'][0]
b = m['architecture']['64bit']
assert i['InstallerUrl']==b['url']=='{{EXE}}' and i['InstallerSha256']==b['hash']=='{{SHA256}}'
assert w['pgextwin.pgextwin.locale.en-US.yaml']['License']==m['license']=='{{LICENSE}}'
assert all(t in c['awesome']['body'] for t in ('{{CATALOG_URL}}','63 extensions','296 extension','29 non-included','CLI 1.0'))
packs['1093'] = verdict(len(c), external=0, channels=sorted(c), slotRows=0)

lock = read(file(1094,'selector-review-lock.json'))
out['selectorDependencies'] = {k:lock[k] for k in ('inputs','design','historicalSelectorHeads')}
assert sha(inputs)==lock['inputs']['sha256'] and sha(file(1094,'design.json'))==lock['design']['sha256']
engine = runpy.run_path(str(file(1094,'selector-review.py')))['SelectorReview'](history, inputs)
pairs = [(g,x) for g in routes['groups'] for x in g['slots']]
ordinary = {k for k,v in classes.items() if v=='ordinary'}
assert unique(x['slot'] for g,x in pairs)==ordinary==unique(
    k for g in engine.design['groups'] for k in g['slots'])
picked = Counter()
for g,x in pairs:
    k = x['slot']
    r = roster[x['ordinal']-1]
    assert (r['slot_key'],r['pgVersion']) == (k,x['pg'])
    y = engine.select(k,'build_compare')
    assert y['slot']==k and y['historicalRoute']['mode']==x['sourceMode']
    assert y['comparedHistoricalSelectors']==x['selectors']
    assert y['selectedHistoricalSelectorPr']==min(x['selectors'])
    assert (y['helperPr'],y['helperHead'],y['helperPath'])==(g['pr'],g['head'],g['helper'])
    assert not y['actualFrozenSelectorAdmitted'] and not y['dispatchReady'] and y['status'].startswith('HOLD')
    picked[str(min(x['selectors']))]+=1
packs['1094'] = verdict(len(pairs), selected=picked, ordinaryOverlap=len(ordinary),
    missing=0, duplicate=0, extra=0, selectorMismatch=0, admitted=0)

matrix = rows(1096)
assert unique(x['slot'] for x in matrix)==slots
for x in matrix:
    r = roster[x['ordinalIn296Plan']-1]
    assert (x['slot'],x['extension'],x['pgMajor'],x['pgVersion']) == (
        r['slot_key'],r['extension'],r.get('pg_major',r.get('pgMajor')),r.get('pg_version',r.get('pgVersion')))
    assert x['executedCount']==x['formalVerificationPassedCount']==0
    z = x['resultPlaceholder']
    assert z['executionStatus']=='NOT_EXECUTED_DIRECT_INPUT_ONLY'
    assert z['cliInstallExitCode'] is None and z['sqlSmokePassed'] is None
pg = Counter(str(x['pgMajor']) for x in matrix)
assert pg == read(file(1096,'*summary.json'))['matrixMetrics']['byPgMajor']
packs['1096'] = verdict(len(matrix), pg=pg, executed=0, overlap=counts)
target = Path(__file__).with_name('audit.json')
assert read(target)==out
print('OK', counts)
