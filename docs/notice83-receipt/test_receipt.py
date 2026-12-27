import copy
import hashlib
import io
import unittest
import zipfile

from jsonschema import ValidationError
from receipt import check, emit, schema, unique


def sample(slot):
    ext, pg = slot.split('|')
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w') as z:
        z.writestr('synthetic.txt', slot)
    digest = hashlib.sha256(data.getvalue()).hexdigest()
    ctx = dict(slot=slot, runId=12, attempt=2, job='build', head='a'*40)
    run = dict(ctx, repository='pgextwin/build-clean-candidate',
               workflow='.github/workflows/build-extension.yml', workflowSha='b'*40,
               version='notice-receipt-v1', mode='normal', purpose='final')
    evidence = dict(run=run, recipe=dict(context=ctx.copy(), recipeSha256='c'*64),
                    verification=dict(context=ctx.copy(), upstreamResult='pass',
                                      zipSha256=digest, licenseSetSha256='d'*64),
                    package=dict(context=ctx.copy(), zipSha256=digest, artifactId=4, artifactSha256='e'*64,
                                 artifactName=f'{ext}-pg{pg}-windows-x64'))
    return evidence, data.getvalue()


class Receipt(unittest.TestCase):
    def test_scope(self):
        names = ('h3 http hypopg odbc_fdw orafce pg_cron pg_show_plans pg_squeeze '
                 'pg_stat_monitor pg_tle pglogical pgmq pgq pldebugger roaringbitmap set_user')
        slots = {f'{e}|{v}' for e in names.split() for v in range(15, 20)}
        slots.update(f'pg_hint_plan|{v}' for v in range(17, 20))
        self.assertCountEqual(slots, schema['properties']['slot']['enum'])
        for slot in slots:
            evidence, inner = sample(slot)
            check(emit(**evidence), evidence, inner)

    def test_changes(self):
        evidence, inner = sample('h3|15')
        row = emit(**evidence)
        for key in row:
            altered = row.copy()
            del altered[key]
            with self.assertRaises(ValidationError):
                check(altered, evidence, inner)
        for k, v in dict(head='f'*40, recipeSha256='f'*64, licenseSetSha256='f'*64,
                         attempt=1, runId=13, artifactId=6, purpose='diagnostic',
                         upstreamResult='skip', extra=True, slot='pg_hint_plan|15').items():
            with self.assertRaises((ValueError, ValidationError)):
                check({**row, k: v}, evidence, inner)
        with self.assertRaises(ValueError):
            check(row, evidence, inner+b'x')
        with self.assertRaises(ValueError):
            unique([('attempt', 1), ('attempt', 2)])

    def test_mixed(self):
        evidence, _ = sample('h3|15')
        for part in ('recipe', 'verification', 'package'):
            mixed = copy.deepcopy(evidence)
            mixed[part]['context']['attempt'] = 1
            with self.assertRaises(ValueError):
                emit(**mixed)
        evidence['verification']['zipSha256'] = '0'*64
        with self.assertRaises(ValueError):
            emit(**evidence)


if __name__ == '__main__':
    unittest.main()
