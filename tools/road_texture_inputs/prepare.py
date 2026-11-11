"""Convert the exact common C1B PNG catalog into a fresh private directory."""
from pathlib import Path
import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import re
import threading
import time


def load_core(c):
    p = Path(c['core']['path'])
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != c['core']['sha256']:
        raise ValueError('CORE_PIN')
    spec = importlib.util.spec_from_file_location('reviewed_native_helpers', p)
    m = importlib.util.module_from_spec(spec)
    exec(compile(data, str(p), 'exec'), m.__dict__)
    return m


def catalog(c, core):
    manifest = core.load(c['c1b']['path'], c['c1b']['sha256'])
    rows = [x for x in manifest['files'] if x['dest'].endswith('.png')]
    core.need(rows and all(x['scope'] == 'common' for x in rows), 'PNG_SCOPE')
    names = [Path(x['dest']).name for x in rows]
    core.need(len(set(names)) == len(names) and all(
        re.fullmatch(r'[ms]_\d{3}_\d{3}_(lco|lca)\.png', n) for n in names), 'PNG_NAMES')
    return rows


def source_check(c, rows, core, seconds=300):
    until = time.monotonic() + seconds
    for arm in ['control', 'candidate']:
        for row in rows:
            p = Path(c['source_stage']) / arm / 'root' / row['dest']
            got = core.read_hash(p, row['bytes'], until)
            core.need((got['bytes'], got['sha256']) == (row['bytes'], row['sha256']), 'SOURCE_CHANGED')


def prepare(c):
    core = load_core(c)
    for row in c['tools'] + c['scripts']:
        core.pincheck(row)
    rows = catalog(c, core)
    source_check(c, rows, core)
    root = Path(c['output'])
    core.guard(root.parent)
    root.mkdir(exist_ok=False)
    for sub in ['png', 'paa', 'logs', 'work']:
        (root / sub).mkdir()
    core.dump(root / 'contract.json', c)
    until = time.monotonic() + 300
    for row in rows:
        dst = root / 'png' / Path(row['dest']).name
        got = core.read_hash(Path(c['source_stage']) / 'control/root' / row['dest'], row['bytes'], until, dst)
        core.need(got['sha256'] == row['sha256'], 'COPY_PIN')
    start = time.monotonic()
    until = start + 600
    stopped = threading.Event()
    records = []
    converter = c['converter']
    core.need(any(x['path'] == converter for x in c['tools']), 'CONVERTER_UNPINNED')

    def job(row):
        core.need(not stopped.is_set() and time.monotonic() < until, 'QUEUE_STOPPED')
        name = Path(row['dest']).name
        src = root / 'png' / name
        dst = root / 'paa' / Path(name).with_suffix('.paa')
        private = root / 'work' / Path(name).stem
        private.mkdir()
        try:
            receipt = core.proc_run([converter, str(src), str(dst)], private,
                                    root / 'logs' / Path(name).stem,
                                    min(10, until-time.monotonic()), 1073741824,
                                    env_extra={'TEMP': str(private), 'TMP': str(private)})
            core.need(receipt['rc'] == 0 and receipt['reason'] is None, 'CONVERTER_FAILED')
            log = (Path(receipt['stdout']['path']).read_bytes() +
                   Path(receipt['stderr']['path']).read_bytes()).decode('utf-8', 'replace').replace('\0', '')
            core.need(not re.search(r'\b(error|fatal)\b', log, re.I), 'CONVERTER_LOG_ERROR')
            generated = core.read_hash(dst, 4194304, until)
            copied = core.read_hash(src, row['bytes'], until)
            core.need(copied['sha256'] == row['sha256'], 'COPIED_PNG_CHANGED')
            return {'source': row, 'png': copied, 'paa': generated, 'receipt': receipt}
        except BaseException:
            stopped.set()
            raise

    error = None
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            pending = {pool.submit(job, row) for row in rows}
            try:
                for future in concurrent.futures.as_completed(pending):
                    records.append(future.result())
                    if len(records) % 64 == 0:
                        core.dump(root / 'progress.json', {'complete': len(records), 'total': len(rows), 'seconds': time.monotonic()-start})
                    core.need(sum(x['paa']['bytes'] + x['png']['bytes'] for x in records) < 1073741824, 'CATALOG_SIZE')
            except BaseException:
                stopped.set()
                for future in pending:
                    future.cancel()
                raise
    except BaseException as exc:
        error = type(exc).__name__ + ':' + str(exc)
    finally:
        report = {'status': 'CONVERTED_UNVERIFIED' if error is None else 'INCOMPLETE',
                  'error': error, 'conversion_seconds': time.monotonic()-start,
                  'records': records, 'source_postcheck': False, 'tools_postcheck': False}
        core.dump(root / 'report.json', report)
    source_check(c, rows, core)
    report['source_postcheck'] = True
    for row in c['tools'] + c['scripts']:
        core.pincheck(row)
    report['tools_postcheck'] = True
    core.dump(root / 'report.json', report)
    core.need(error is None and len(records) == len(rows), 'CONVERSION_INCOMPLETE')
    print(json.dumps({k: v for k, v in report.items() if k != 'records'}), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--contract', required=True)
    p.add_argument('--sha', required=True)
    a = p.parse_args()
    b = Path(a.contract).read_bytes()
    if hashlib.sha256(b).hexdigest() != a.sha:
        raise ValueError('CONTRACT_PIN')
    prepare(json.loads(b))
