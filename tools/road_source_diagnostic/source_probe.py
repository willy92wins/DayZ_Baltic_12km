"""One read-only SOURCE pass with bounded, attributed progress; no map changes."""
import argparse
from collections import Counter
import functools
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('baltic_source_reader', HERE / 'source_reader.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


class Trace:
    def __init__(self, output):
        self.start = time.monotonic_ns()
        self.stream = Path(output).open('xb')
        self.stage = 'contract'
        self.stack = []
        self.counts = Counter()
        self.inclusive_ns = Counter()
        self.completed_files = 0
        self.completed_bytes = 0
        self.cost_ns = 0
        self.journal_bytes = 0
        self.last_emit = 0
        self.last_failure = None
        self.last_path = None
        self.stage_results = []
        self.emit(force=True)
        os.fsync(self.stream.fileno())

    def snapshot(self):
        return {'elapsed_ns': time.monotonic_ns() - self.start, 'stage': self.stage,
                'stack': list(self.stack), 'calls': dict(self.counts),
                'inclusive_ns': dict(self.inclusive_ns), 'completed_files': self.completed_files,
                'completed_bytes': self.completed_bytes, 'instrumentation_ns': self.cost_ns,
                'last_failure': self.last_failure, 'last_path': self.last_path}

    def emit(self, force=False):
        begin = time.monotonic_ns()
        if not force and begin - self.last_emit < 1_000_000_000:
            return
        raw = (json.dumps(self.snapshot(), separators=(',', ':')) + '\n').encode()
        if self.journal_bytes + len(raw) > 1_048_576:
            raise reader.Stop('JOURNAL_CAP')
        self.stream.write(raw)
        self.stream.flush()
        self.journal_bytes += len(raw)
        self.last_emit = begin
        self.cost_ns += time.monotonic_ns() - begin

    def wrap(self, name, fn):
        @functools.wraps(fn)
        def wrapped(*args, **kwargs):
            begin = time.monotonic_ns()
            path = str(args[0]) if args and isinstance(args[0], (str, Path)) else None
            if args and isinstance(args[0], dict) and 'path' in args[0]:
                path = args[0]['path']
            if path is not None:
                self.last_path = path
            self.stack.append({'function': name, 'path': path})
            self.counts[name] += 1
            self.emit()
            try:
                result = fn(*args, **kwargs)
                if name == 'read_hash':
                    row = result[0] if isinstance(result, tuple) else result
                    self.completed_files += 1
                    self.completed_bytes += row['bytes']
                return result
            except BaseException as exc:
                if self.last_failure is None:
                    self.last_failure = {'type': type(exc).__name__, 'message': str(exc),
                                         'stage': self.stage, 'stack': list(self.stack)}
                raise
            finally:
                self.inclusive_ns[name] += time.monotonic_ns() - begin
                self.stack.pop()
        return wrapped

    def phase(self, name, fn):
        self.stage = name
        self.emit(force=True)
        start = time.monotonic_ns()
        result = fn()
        self.stage_results.append({'stage': name, 'elapsed_ns': time.monotonic_ns() - start})
        self.emit(force=True)
        return result


def run(contract_path, pin, output, budget=120):
    output = Path(output)
    output.mkdir(exist_ok=False)
    trace = Trace(output / 'progress.jsonl')
    deadline = time.monotonic() + budget
    originals = {}
    names = ['guard', 'read_hash', 'pincheck', 'load', 'inventory', 'scan',
             'canonical', 'profile', 'mappings', 'inputs']
    for name in names:
        originals[name] = getattr(reader, name)
        setattr(reader, name, trace.wrap(name, originals[name]))
    status, reason, rc = 'SOURCE_READ_COMPLETE', None, 0
    source = {}
    try:
        c = trace.phase('contract', lambda: reader.load(contract_path, pin, deadline))
        reader.need(c['schema'] == 'road-c1c2a-preparation.v1', 'SCHEMA')
        reader.need(len([r for r in c['evidence'] if r['path'] == sys.executable]) == 1,
                    'INTERPRETER_BINDING')
        trace.phase('inputs', lambda: reader.inputs(c, deadline))
        profiles = trace.phase('profile', lambda: reader.profile(c, deadline))
        arms, fixed = trace.phase('mappings', lambda: reader.mappings(c, deadline))
        for arm, table in arms.items():
            root = Path(c['source_stage']) / arm / 'root'
            trace.phase(arm + '.inventory', lambda: reader.inventory(root, table, deadline))
            def hashes():
                rows = {}
                for name, want in table.items():
                    row = reader.read_hash(root / name, 134217728 if name.lower().endswith('.wrp') else 67108864, deadline)
                    reader.need((row['bytes'], row['sha256']) == (want['bytes'], want['sha256']), 'PIN')
                    rows[name] = row
                return {'files': len(rows), 'bytes': sum(r['bytes'] for r in rows.values()),
                        'rows_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()}
            source[arm] = trace.phase(arm + '.hash', hashes)
        reader.need(time.monotonic() < deadline, 'BUDGET')
    except reader.Stop as exc:
        reason = str(exc)
        status = 'INCONCLUSIVE_BUDGET' if reason == 'BUDGET' else 'REJECTED_CURRENT_INPUT'
        rc = 2 if reason == 'BUDGET' else 1
    except OSError as exc:
        status, reason, rc = 'INCONCLUSIVE_IO', type(exc).__name__ + ':' + str(exc), 2
    finally:
        for name, fn in originals.items():
            setattr(reader, name, fn)
        trace.emit(force=True)
        os.fsync(trace.stream.fileno())
        trace.stream.close()
    report = {'status': status, 'reason': reason, 'contract_sha256': pin,
              'budget_s': budget, 'elapsed_ns': time.monotonic_ns() - trace.start,
              'stages': trace.stage_results, 'trace': trace.snapshot(), 'source': source,
              'source_mutations': False, 'native_launch': False,
              'claim': 'CURRENT_READ_DIAGNOSTIC_ONLY_NOT_HISTORICAL_CAUSE',
              'timing_scope': 'inclusive nesting; instrumentation_ns counts journal writes only'}
    with (output / 'report.json').open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps({'status': status, 'reason': reason, 'stage': trace.stage,
                      'elapsed_s': report['elapsed_ns'] / 1e9}), flush=True)
    return rc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--contract', required=True)
    parser.add_argument('--sha', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    return run(args.contract, args.sha, args.output)


if __name__ == '__main__':
    sys.exit(main())
