"""Extract only reviewed read helpers, never execute a consumed entrypoint."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111\backup\prepare_pair_c1c2a.py')
PIN = '07c671ea1079901166b61b016c0eb19916126e14763e3cd10db87b3303f3d1e8'
NAMES = {'Stop', 'need', 'ident', 'guard', 'read_hash', 'pincheck', 'load',
         'relative', 'dirs_for', 'inventory', 'scan', 'canonical', 'profile',
         'mappings', 'inputs'}


def main():
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    source = raw.decode('utf-8')
    body = ['"""Pinned read-only helpers extracted from C1C2A; no historical CLI import."""',
            'from pathlib import Path', 'import hashlib,json,os,stat,time']
    provenance = []
    for node in ast.parse(source).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in NAMES:
            code = ast.get_source_segment(source, node)
            if node.name == 'read_hash':
                # Copying is disabled before any file access. Retain the reader's
                # original guard/handle/hash/identity implementation for comparison.
                code = code.replace("    p=Path(p);guard(p);", "    need(copy is None,'READ_ONLY')\n    p=Path(p);guard(p);", 1)
                start = code.index('        if copy is not None:')
                end = code.index("        with p.open('rb')", start)
                code = code[:start] + code[end:]
                code = code.replace("                if out:need(out.write(b)==len(b),'WRITE')\n", '')
                code = code.replace('        if out:out.flush();os.fsync(out.fileno())\n', '')
                code = code.replace('        if out:out.close()', '        pass')
            body.append(code)
            provenance.append({'name': node.name, 'source_line': node.lineno,
                               'source_end': node.end_lineno,
                               'change': 'copy path disabled/removed' if node.name == 'read_hash' else 'exact'})
    assert {r['name'] for r in provenance} == NAMES
    target = HERE / 'source_reader.py'
    with target.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write('\n\n'.join(body) + '\n')
    with (HERE / 'extraction.json').open('x', encoding='utf-8') as stream:
        json.dump({'source_sha256': PIN, 'source': str(SOURCE),
                   'target_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                   'symbols': provenance}, stream, indent=2)
    print(json.dumps({'symbols': len(provenance), 'target': str(target)}))


if __name__ == '__main__':
    main()
