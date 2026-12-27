"""Run with #1198 manifest.json, saved EN HTML and saved JA HTML, in that order."""
import hashlib
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def inspect(page, seeds, lang):
    # The public generator emits XML-compatible rows in this tier only.
    tier = page.split('data-not-included-tier="cli-unsupported"')[1].split('</details>')[0]
    body = ET.fromstring('<tbody>' + tier.split('<tbody>')[1].split('</tbody>')[0] + '</tbody>')
    rows = {}
    for tr in body.findall('tr'):
        key = tr.attrib['data-not-included-id']
        assert key not in rows and key in seeds, key
        cells = tr.findall('td')
        link = cells[0].find('a')
        rows[key] = dict(displayName=tr.findtext('th') or '',
                         officialUrl=link.get('href', '') if link is not None else '',
                         officialLabel=cells[0].findtext('a') or '',
                         reason=cells[1].text or '',
                         lastReviewedOn=tr.findtext('.//time') or '')
    result = {}
    for key, seed in seeds.items():
        expected = dict(displayName=seed['displayName'][lang], reason=seed['reason'][lang],
                        officialUrl=seed['officialUrl'], lastReviewedOn=seed['lastReviewedOn'])
        assert all(v.strip() for v in expected.values())
        actual = rows.get(key, {})
        missing = [k for k in [*expected, 'officialLabel'] if not actual.get(k, '').strip()]
        changed = [k for k, v in expected.items() if k not in missing and actual[k] != v]
        result[key] = [key in rows, missing, changed]
    return result


def audit(source, en, ja):
    seeds = {r['seed']['id']: r['seed'] for r in source['entries']}
    assert len(seeds) == len(source['entries']) == 29 and seeds.keys().isdisjoint(source['watch'])
    report = {}
    for lang, path in [('en', en), ('ja', ja)]:
        raw = path.read_bytes()
        page = raw.decode()
        assert f'<html lang="{lang}"' in page
        result = inspect(page, seeds, lang)
        report[lang] = dict(sha256=hashlib.sha256(raw).hexdigest(), entries=result)
        print(lang, sum(v[0] for v in result.values()), 'visible /29')
        # Removing an anchor must affect just its row, even with a populated summary.
        key = next(k for k, v in result.items() if v[0])
        start = page.index(f'data-not-included-id="{key}"')
        mutated = page[:start] + page[start:].replace('href=', 'data-disabled=', 1)
        check = inspect(mutated, seeds, lang)
        assert 'officialUrl' in check[key][1] and [k for k in check if check[k] != result[k]] == [key]
    return report


if __name__ == '__main__':
    source, en, ja = map(Path, sys.argv[1:])
    actual = audit(json.loads(source.read_bytes()), en, ja)
    assert actual == json.loads(Path(__file__).with_name('manifest.json').read_bytes())
    print('PASS both snapshots and isolated link mutations')
