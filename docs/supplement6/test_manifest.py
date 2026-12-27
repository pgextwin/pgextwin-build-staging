"""Run with the clean checkout, paginated artifact JSON, runs JSON and ZIP directory."""
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HEAD = '01b8be6266b5054ec5f5f695828309f8c1e22beb'
SCOPE = 'pg_partman pg_statviz pg_variables pgtap pg_background vector'.split()
manifest = Path(__file__).with_name('manifest.json')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replay(root, inventory, history, archives):
    artifacts = [a for page in json.loads(inventory.read_text()) for a in page['artifacts']]
    runs = {r['id']: r for r in json.loads(history.read_text())['workflow_runs']}
    rows = []
    for name in SCOPE:
        folder = root / 'extensions' / name
        spec = json.loads((folder / 'extension.json').read_text())
        assert spec['license']['verifyAgainstUpstream']
        license_bytes = (folder / 'licenses/LICENSE').read_bytes()
        for major in spec['postgresql']['majors']:
            row = dict(extension=name, major=major, version=spec['upstream']['version'],
                       licenseSha256=digest(license_bytes), evidence=None)
            rows.append(row)
            for a in artifacts:
                if a['name'] != f'{name}-pg{major}-windows-x64':
                    continue
                run = runs[a['workflow_run']['id']]
                assert run['head_sha'] == HEAD and run['conclusion'] == 'success'
                assert run['path'] == '.github/workflows/build-extension.yml'
                raw = (archives / f"{a['id']}.zip").read_bytes()
                assert 'sha256:' + digest(raw) == a['digest']
                asset = f"{name}-v{row['version']}-pg{major}-windows-x64.zip"
                with ZipFile(io.BytesIO(raw)) as outer:
                    data = outer.read(asset)
                    assert digest(data) == outer.read(asset + '.sha256').decode().split()[0].lower()
                with ZipFile(io.BytesIO(data)) as package:
                    assert package.read('LICENSE') == license_bytes
                    info = json.loads(package.read('PACKAGE-INFO.json'))
                assert info['package']['name'] == name and info['buildMode'] == 'normal'
                assert info['upstream'] == spec['upstream']
                assert info['source']['packagingCommit'] == HEAD
                assert info['postgresql']['major'] == major
                assert info['workflowRun']['id'] == run['id']
                assert info['workflowRun']['attempt'] == run['run_attempt']
                assert row['evidence'] is None
                row['evidence'] = dict(run=run['id'], attempt=run['run_attempt'],
                                       artifact=a['id'], outerSha256=digest(raw),
                                       packageSha256=digest(data), tested=info['postgresql']['testedVersion'])
    return dict(cleanHead=HEAD, slots=rows)


if __name__ == '__main__':
    result = replay(*map(Path, sys.argv[1:]))
    assert result == json.loads(manifest.read_text())
    rows = result['slots']
    assert len(rows) == 29 and sum(bool(r['evidence']) for r in rows) == 19
    print('PASS 19/29 verified, 10 without clean package evidence')
