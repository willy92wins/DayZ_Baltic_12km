"""Extract the installed, uncompressed bin/config entry for read-only diagnosis.

PBO table: tools/playtest/verify_pbo.py:19-37. CfgConvert command:
tools/playtest/build_inheritance_variant.py:21. Never edits an installed file.
"""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import time

ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111\native-inputs-discovery')
PBO = Path(r'C:\Program Files (x86)\Steam\steamapps\common\DayZ\dta\bin.pbo')
CFG = Path(r'C:\Program Files (x86)\Steam\steamapps\common\DayZ Tools\Bin\CfgConvert\CfgConvert.exe')
PINS = {PBO: '529a42194a5f22f14fc1e49534bf38c505373c1871394c7372a0a11ce434894b',
        CFG: '4c4fc15ef9773b42b4191155d4e243d8c95d3156cf7b6f24e7d84dea7cd15a4c'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    before = {str(p): sha(p.read_bytes()) for p in PINS}
    assert all(before[str(p)] == h for p, h in PINS.items()), 'INPUT_CHANGED'
    ROOT.mkdir(exist_ok=False)
    (ROOT / 'source-backup.pbo').write_bytes(PBO.read_bytes())
    b = (ROOT / 'source-backup.pbo').read_bytes()
    assert sha(b) == PINS[PBO]
    pos = 0

    def string():
        nonlocal pos
        end = b.index(b'\0', pos)
        value = b[pos:end].decode('utf-8')
        pos = end + 1
        return value

    entries = []
    while True:
        name = string()
        method, original, reserved, timestamp, size = struct.unpack_from('<5I', b, pos)
        pos += 20
        if not name:
            if method == 0x56657273:
                while string():
                    string()
                continue
            break
        assert method == 0 and name not in [x[0] for x in entries]
        entries.append((name, size))
    selected = None
    for name, size in entries:
        data = b[pos:pos + size]
        assert len(data) == size
        pos += size
        if name == 'config.bin':
            selected = data
    assert selected and selected[:4] == b'\0raP'
    (ROOT / 'config.bin').write_bytes(selected)
    args = [str(CFG), '-txt', '-dst', str(ROOT / 'config.cpp'), str(ROOT / 'config.bin')]
    start = time.monotonic()
    result = subprocess.run(args, cwd=ROOT, capture_output=True, timeout=30,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    (ROOT / 'stdout.txt').write_bytes(result.stdout)
    (ROOT / 'stderr.txt').write_bytes(result.stderr)
    after = {str(p): sha(p.read_bytes()) for p in PINS}
    report = dict(command=args, rc=result.returncode, seconds=time.monotonic()-start,
                  inputs_before=before, inputs_after=after,
                  config_bin_sha256=sha(selected), entries=entries)
    (ROOT / 'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    assert before == after and result.returncode == 0
    assert (ROOT / 'config.cpp').stat().st_size > 0
    print(json.dumps(report))


if __name__ == '__main__':
    main()
