"""Prepare a new local directory from pinned inputs. No Git writes."""
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


def generate(m, frozen, old, projection):
    def read(path):
        return subprocess.check_output(['git', '-C', frozen, 'show', m['frozen'] + ':catalog/' + path])

    outputs = {}
    for row in m['files']:
        if row['source'].startswith('catalog/'):
            outputs[row['path']] = read(row['source'][8:])
    raw = read('registry/private/central-candidates.json')
    assert [digest(x) for x in (raw, old, projection)] == m['inputSHA256']
    registry = json.loads(raw)
    assert registry['releaseEligible'] is False
    matrix = {p['id']: sorted(t['pgMajor'] for t in p['targets']) for p in registry['packages']}
    assert matrix == m['matrix'] and len(registry['packages']) == 63
    tiers = json.loads(old)['tiers']
    excluded = json.loads(projection)['items']
    watch = tiers[1]['items']
    assert [i['id'] for i in excluded] == m['excluded']
    assert [i['id'] for i in watch] == m['watch']
    assert len(tiers) == 2 and len(tiers[0]['items']) == 8
    assert {i['id'] for i in tiers[0]['items']} <= set(m['excluded'])
    assert all(set(i) == {'id','displayName','reason','lastReviewedOn','officialUrl'} for i in excluded)
    outputs['site/data/not-included.json'] = projection
    outputs['site/data/official-watch.json'] = encode({'items': watch})
    outputs['site/data/central-preview.json'] = encode({'releaseEligible': False, 'matrix': matrix})
    intro = read('README.md').split(b'## Private integration preview')[0].decode()
    for lang, name, headings in [
        ('en','README.md',['Private preview only','Non-included','Official builds under observation','Central candidates']),
        ('ja','README_ja.md',['非公開プレビュー','非収録','公式配布物の確認対象','中央ビルド候補'])]:
        lines = ['# pgextwin · ' + headings[0]]
        for title, group in zip(headings[1:], [excluded, watch]):
            lines += ['', '## ' + title, '']
            for item in group:
                lines.append('- ' + item['displayName'][lang] + ' (' + item['id'] + ') — ' +
                             item['reason'][lang] + ' <' + item['officialUrl'] + '>')
        lines += ['', '## ' + headings[3], '']
        lines += ['- ' + k + ' · PG ' + ', '.join(map(str, v)) for k,v in sorted(matrix.items())]
        body = '\n'.join(lines) + '\n'
        outputs[name] = (body + ('\n' + intro if lang == 'en' else '\n[English](README.md)\n')).encode()
        outputs['site/'+lang+'/index.html'] = (
            f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="robots" content="noindex">'
            '<title>pgextwin</title><pre style="white-space:pre-wrap">' + html.escape(body) + '</pre></html>\n').encode()
    return outputs


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    frozen, old, projection, target = map(Path, sys.argv[1:])
    m = json.loads(Path(__file__).with_name('manifest.json').read_bytes())
    outputs = generate(m, frozen, old.read_bytes(), projection.read_bytes())
    assert {k:digest(v) for k,v in outputs.items()} == {r['path']:r['sha256'] for r in m['files']}
    target.mkdir()
    for path, data in outputs.items():
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    print(len(outputs), 'local files verified')
