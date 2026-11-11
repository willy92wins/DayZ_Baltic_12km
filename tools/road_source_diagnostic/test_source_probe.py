import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('source_probe', HERE / 'source_probe.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
r = probe.reader


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=HERE)
        self.base = Path(self.temp.name)
        self.file = self.base / 'abc.bin'
        self.file.write_bytes(b'abc')
        # Published SHA-256 test vector, independent from reader.
        self.pin = {'path': str(self.file), 'bytes': 3,
                    'sha256': 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'}

    def tearDown(self):
        self.temp.cleanup()

    def test_identity_hash_and_read_only(self):
        got = r.pincheck(self.pin)
        self.assertEqual(got['bytes'], 3)
        self.assertEqual(got['sha256'], self.pin['sha256'])
        destination = self.base / 'copy'
        with self.assertRaisesRegex(r.Stop, 'READ_ONLY'):
            r.read_hash(self.file, copy=destination)
        self.assertFalse(destination.exists())

    def test_wrong_pin_and_deadline(self):
        with self.assertRaisesRegex(r.Stop, 'PIN'):
            r.pincheck({**self.pin, 'sha256': '0' * 64})
        with self.assertRaisesRegex(r.Stop, 'BUDGET'):
            r.read_hash(self.file, deadline=time.monotonic() - 1)

    def test_budget_report_localized(self):
        contract = self.base / 'contract.json'
        contract.write_bytes(b'{}')
        output = self.base / 'budget-output'
        rc = probe.run(contract, hashlib.sha256(b'{}').hexdigest(), output, budget=0)
        report = json.loads((output / 'report.json').read_text())
        self.assertEqual(rc, 2)
        self.assertEqual(report['status'], 'INCONCLUSIVE_BUDGET')
        self.assertEqual(report['trace']['last_failure']['stack'][-1]['path'], str(contract))

    def test_inventory_extra_file_and_directory(self):
        r.inventory(self.base, {'abc.bin': self.pin}, time.monotonic() + 10)
        (self.base / 'extra').mkdir()
        with self.assertRaisesRegex(r.Stop, 'INVENTORY'):
            r.inventory(self.base, {'abc.bin': self.pin}, time.monotonic() + 10)
        (self.base / 'extra').rmdir()
        (self.base / 'extra').write_bytes(b'x')
        with self.assertRaisesRegex(r.Stop, 'INVENTORY'):
            r.inventory(self.base, {'abc.bin': self.pin}, time.monotonic() + 10)

    def test_reparse_simulated(self):
        original = Path.lstat
        def fake(p):
            value = original(p)
            if p == self.base:
                class Reparse:
                    st_mode = value.st_mode
                    st_file_attributes = 1024
                return Reparse()
            return value
        with patch.object(Path, 'lstat', fake):
            with self.assertRaisesRegex(r.Stop, 'REPARSE'):
                r.read_hash(self.file)

    def test_partial_read_rejected(self):
        original = Path.open
        class Truncated:
            def __init__(self, stream): self.stream = stream
            def __enter__(self): return self
            def __exit__(self, *args): self.stream.close()
            def fileno(self): return self.stream.fileno()
            def read(self, count): return b''
        def opening(p, *args, **kwargs):
            stream = original(p, *args, **kwargs)
            return Truncated(stream) if p == self.file and args == ('rb',) else stream
        with patch.object(Path, 'open', opening):
            with self.assertRaisesRegex(r.Stop, 'IDENTITY'):
                r.read_hash(self.file)

    def test_mutation_during_read_rejected(self):
        original = Path.open
        path = self.file
        class Mutating:
            def __init__(self, stream): self.stream = stream; self.once = False
            def __enter__(self): return self
            def __exit__(self, *args): self.stream.close()
            def fileno(self): return self.stream.fileno()
            def read(self, count):
                value = self.stream.read(count)
                if not self.once:
                    self.once = True
                    with original(path, 'ab') as target: target.write(b'x')
                return value
        def opening(p, *args, **kwargs):
            stream = original(p, *args, **kwargs)
            return Mutating(stream) if p == self.file and args == ('rb',) else stream
        with patch.object(Path, 'open', opening):
            with self.assertRaisesRegex(r.Stop, 'IDENTITY'):
                r.read_hash(self.file)

    def test_rejection_has_path_and_no_source_change(self):
        manifest = {'schema': 'road-c1c2a-preparation.v1',
                    'evidence': [{'path': os.sys.executable}]}
        contract = self.base / 'contract.json'
        contract.write_text(json.dumps(manifest))
        data = contract.read_bytes()
        output = self.base / 'output'
        rc = probe.run(contract, '0' * 64, output)
        report = json.loads((output / 'report.json').read_text())
        self.assertEqual(rc, 1)
        self.assertEqual(report['reason'], 'PIN')
        self.assertEqual(report['trace']['last_failure']['stack'][-1]['path'], str(contract))
        self.assertEqual(data, contract.read_bytes())
        with self.assertRaises(FileExistsError):
            probe.run(contract, hashlib.sha256(data).hexdigest(), output)

    def test_complete_miniature_source(self):
        manifest = self.base / 'manifest.json'
        manifest.write_text(json.dumps({'files': [{'scope': 'common', 'dest': 'abc.bin',
                                                  **self.pin}]}))
        def pin(path):
            return {'path': str(path), 'bytes': path.stat().st_size,
                    'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        for arm in ('control', 'candidate'):
            root = self.base / 'source' / arm / 'root'
            root.mkdir(parents=True)
            (root / 'abc.bin').write_bytes(b'abc')
        c = {'schema': 'road-c1c2a-preparation.v1', 'c1b': pin(manifest),
             'c1b_consumer': self.pin, 'tool_files': [], 'tools': {},
             'include': self.pin, 'exclude': self.pin, 'preflight': self.pin,
             'preflight_original': self.pin, 'os_helper': self.pin,
             'evidence': [pin(Path(os.sys.executable))], 'profile_roots': [],
             'source_stage': str(self.base / 'source'),
             'fixed_destinations': {'include': 'fixed/include.lst', 'exclude': 'fixed/exclude.lst',
                                    'preflight': 'fixed/preflight-local.py'}}
        contract = self.base / 'contract.json'
        contract.write_text(json.dumps(c))
        output = self.base / 'output'
        # Only the host-specific alias is out of scope in this portable fixture.
        with patch.object(r, 'canonical', lambda c, until: None):
            rc = probe.run(contract, pin(contract)['sha256'], output)
        report = json.loads((output / 'report.json').read_text())
        self.assertEqual(rc, 0)
        self.assertEqual(report['status'], 'SOURCE_READ_COMPLETE')
        self.assertEqual(report['source']['control']['files'], 1)
        self.assertEqual(report['source']['candidate']['bytes'], 3)
        self.assertFalse(report['source_mutations'])
        self.assertEqual((self.base / 'source/candidate/root/abc.bin').read_bytes(), b'abc')


if __name__ == '__main__':
    unittest.main()
