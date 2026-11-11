"""Bound the single read-only diagnostic process. No child processes are expected."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
# The historical GIS driver used this existing isolated dependency directory.
# No package installation or global Python is involved.
sys.path.insert(0, 'E:/DayZ-Baltic-Build/shape-repair-20261025/dry-road-build-dependencies-20261028')
import psutil

HERE = Path(__file__).resolve().parent
ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--contract', default=str(ROOT / 'backup/contract.json'))
    parser.add_argument('--sha', default='5ced8364a0a844bfb1baa27d8fb6e98278360be144751720db5fdbd97f5d4636')
    parser.add_argument('--output', default=str(ROOT / 'source-diagnostic'))
    args = parser.parse_args()
    contract, pin = Path(args.contract), args.sha
    raw = contract.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError('CONTRACT_PIN')
    spec = json.loads(raw)
    if len([row for row in spec['evidence'] if row['path'] == sys.executable]) != 1:
        raise ValueError('INTERPRETER_BINDING')
    evidence = Path(args.output)
    evidence.mkdir(exist_ok=False)
    cmd = [sys.executable, '-I', '-B', '-X', 'utf8', str(HERE / 'source_probe.py'),
           '--contract', str(contract), '--sha', pin,
           '--output', str(evidence / 'capture')]
    sources = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
               for p in [HERE / 'source_probe.py', HERE / 'source_reader.py',
                         HERE / 'run_probe.py', contract]}
    for module in list(sys.modules.values()):
        name = getattr(module, '__name__', '')
        path = getattr(module, '__file__', None)
        if name.startswith('psutil') and path:
            sources[path] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    start, peak, reason = time.monotonic(), 0, None
    child, birth, code, samples = None, None, None, 0
    with (evidence / 'stdout.txt').open('xb') as out, (evidence / 'stderr.txt').open('xb') as err:
        try:
            child = subprocess.Popen(cmd, stdout=out, stderr=err,
                                     creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                process = psutil.Process(child.pid)
                birth = process.create_time()
            except psutil.NoSuchProcess:
                process = None
            while child.poll() is None:
                if process is None:
                    reason = 'PROCESS_UNOBSERVED'
                    break
                try:
                    peak = max(peak, process.memory_info().rss)
                    samples += 1
                except psutil.NoSuchProcess:
                    break
                if time.monotonic() - start > 130 or peak > 268435456:
                    reason = 'TIME' if time.monotonic() - start > 130 else 'RSS'
                    break
                time.sleep(0.1)
        except BaseException as exc:
            reason = type(exc).__name__ + ':' + str(exc)
        finally:
            if child is not None and child.poll() is None:
                child.kill()
            if child is not None:
                try:
                    code = child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    reason = 'PROCESS_NOT_RETIRED'
    changed = [path for path, sha in sources.items()
               if hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha]
    artifacts = {}
    for name in ('stdout.txt', 'stderr.txt', 'capture/report.json', 'capture/progress.jsonl'):
        path = evidence / name
        if path.is_file():
            data = path.read_bytes()
            artifacts[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    report_path = evidence / 'capture/report.json'
    report = json.loads(report_path.read_bytes()) if report_path.is_file() else {}
    valid_source = (code == 0 and reason is None and not changed and samples > 0
                    and report.get('status') == 'SOURCE_READ_COMPLETE')
    result = {'command': cmd, 'pid': child.pid if child else None, 'birth': birth, 'returncode': code,
              'elapsed_s': time.monotonic() - start, 'peak_rss': peak, 'reason': reason,
              'inputs': sources, 'changed_code_or_contract': changed,
              'process_exited': child is None or child.poll() is not None,
              'artifacts': artifacts, 'source_read_valid': valid_source, 'rss_samples': samples,
              'limit': 'sampled RSS; no claim about unobserved descendants; external kill only localizes last observed region, not blocked path'}
    (evidence / 'receipt.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result), flush=True)
    return 0 if valid_source else (code if code else 1)


if __name__ == '__main__':
    sys.exit(main())
