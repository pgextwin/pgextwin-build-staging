"""Read-only wave defect signatures. Supply one extension|major per line."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys


def missing_modules(path):
    result = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or '']
        else:
            continue
        for name in names:
            mod = name.split('.')[0]
            if mod not in sys.stdlib_module_names and not (path.parent / (mod + '.py')).is_file():
                result.add(mod)
    return result


def scan(root, slots, header):
    if len(set(slots)) != 180 or len(slots) != 180:
        raise ValueError('expected 180 distinct ordinary slots')
    scripts = root / 'scripts'
    workflow = (root / '.github/workflows/build-extension.yml').read_text()
    windows = workflow.split('runs-on: windows-latest', 1)[1]
    before, checkout, _ = windows.partition('uses: actions/checkout@')
    guarded = checkout and re.search(r'(?m)^\s*git config --global core\.autocrlf false\s*$', before)
    missing = missing_modules(scripts / 'upstream_source.py')
    hits = {k: [] for k in ('autocrlf', 'missing_module', 'unapplied_patch', 'pin', 'unsupported_major')}
    for slot in slots:
        name, pg = slot.split('|')
        if not re.fullmatch(r'[\w-]+', name) or not re.fullmatch(r'1[5-9]', pg):
            raise ValueError(slot)
        folder = root / 'extensions' / name
        recipe = json.loads((folder / 'extension.json').read_text())
        if int(pg) not in recipe['postgresql']['majors']:
            hits['unsupported_major'].append(slot)
            continue
        upstream = recipe['upstream']
        commit = upstream.get('perPostgresql', {}).get(pg, upstream).get('commit', '')
        adapter = (folder / recipe['adapter']['path']).read_text() if recipe.get('adapter') else ''
        code = '\n'.join(line for line in adapter.splitlines() if not line.lstrip().startswith('#'))
        pins = re.findall(r"rev-parse HEAD[^\n]*?-c?ne\s+['\"]([a-f0-9]{40})['\"]", code)
        bad = not re.fullmatch('[a-f0-9]{40}', commit) or any(p != commit for p in pins)
        if name == 'pg_bulkload':
            spec = json.loads((folder / 'build-inputs.json').read_text())
            bad |= hashlib.sha256(header).hexdigest() != spec['legacyHeaderOriginalSHA256']
        if bad:
            hits['pin'].append(slot)
        modules = set(missing) if upstream.get('host', 'github.com') != 'github.com' else set()
        for helper in set(re.findall(r'scripts/([\w.-]+\.py)', code.replace(chr(92), '/'))):
            path = scripts / helper
            modules.update(missing_modules(path) if path.exists() else [helper])
            if '--patch' in code and path.exists():
                code += '\n' + path.read_text()
        if modules:
            hits['missing_module'].append(slot)
        patches = {p.name for p in (folder / 'patches').glob('*.patch')}
        if name == 'pgsentinel' and pg == '15' and '$PostgreSqlMajor -ge 16' in code:
            patches.clear()
        applies = [line for line in code.splitlines() if re.search(r'\bgit\b.*\bapply\b', line)
                   and '--check' not in line]
        if patches and (not applies or any(p not in code for p in patches)):
            hits['unapplied_patch'].append(slot)
        if not guarded and (patches or re.search(r'Get-FileHash|SHA256|sha256', code)):
            hits['autocrlf'].append(slot)
    return hits


if __name__ == '__main__':
    root, keys, header = map(Path, sys.argv[1:])
    print(json.dumps(scan(root, keys.read_text().splitlines(), header.read_bytes()), indent=2))
