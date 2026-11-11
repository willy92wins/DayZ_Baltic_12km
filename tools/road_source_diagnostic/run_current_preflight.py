"""Read-only preflight from the exact isolated syntax fix, in a new location."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')


def main():
    c = json.loads((ROOT / 'backup/contract.json').read_bytes())
    source = Path(c['preflight']['path'])
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == c['preflight']['sha256']
    output = ROOT / 'preflight-current'
    output.mkdir(exist_ok=False)
    script = output / 'preflight-local.py'
    script.write_bytes(raw)
    start = time.monotonic()
    command = [sys.executable, '-I', '-B', str(script)]
    completed = subprocess.run(command, capture_output=True, timeout=30,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    (output / 'stdout.txt').write_bytes(completed.stdout)
    (output / 'stderr.txt').write_bytes(completed.stderr)
    report = {'returncode': completed.returncode, 'elapsed_s': time.monotonic() - start,
              'command': command, 'source': str(source), 'sha256': c['preflight']['sha256'],
              'read_only': True, 'native_build': False, 'game_launched': False}
    (output / 'receipt.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(completed.stdout.decode('utf-8', 'replace'))
    print(json.dumps(report))
    return completed.returncode


if __name__ == '__main__':
    sys.exit(main())
