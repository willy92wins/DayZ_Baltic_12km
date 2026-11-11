"""Calibrate against actual native PAA data and explicit corruptions."""
from pathlib import Path
import hashlib
import importlib.util
import json
import struct
import tempfile
import time
import types
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('consume', Path(__file__).with_name('consume.py'))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
pspec = importlib.util.spec_from_file_location('prepare', Path(__file__).with_name('prepare.py'))
P = importlib.util.module_from_spec(pspec)
pspec.loader.exec_module(P)
NATIVE = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111\prepared-current\work\control\root\dayz_baltic_12km_dev\tb\narva_trial\data\layers')


class Tests(unittest.TestCase):
    def setUp(self):
        self.paa = (NATIVE/'m_000_000_lca.paa').read_bytes()

    def test_both_native_types_and_lzo(self):
        for name, kind in [('m_000_000_lca.paa', 0xff05), ('s_000_000_lco.paa', 0xff01)]:
            im, mips = C.read_paa((NATIVE/name).read_bytes(), kind)
            self.assertEqual(im.size, (512, 512))
            self.assertEqual(mips[-1], (4, 4))

    def test_truncated(self):
        with self.assertRaisesRegex(ValueError, 'TRUNCATED_MIP'):
            C.read_paa(self.paa[:-25], 0xff05)

    def test_wrong_type(self):
        with self.assertRaisesRegex(ValueError, 'PAA_TYPE'):
            C.read_paa(self.paa, 0xff01)

    def test_wrong_offsets(self):
        b = bytearray(self.paa)
        p = b.index(b'GGATSFFO') + 12
        struct.pack_into('<I', b, p, 1)
        with self.assertRaisesRegex(ValueError, 'OFFS'):
            C.read_paa(bytes(b), 0xff05)

    def test_missing_offsets(self):
        with self.assertRaisesRegex(ValueError, 'OFFS'):
            C.read_paa(self.paa.replace(b'GGATSFFO', b'GGATXFFO', 1), 0xff05)

    def test_embedded_zero_offset(self):
        b = bytearray(self.paa)
        p = b.index(b'GGATSFFO') + 12
        values = list(struct.unpack_from('<16I', b, p))
        values.insert(1, 0)
        struct.pack_into('<16I', b, p, *values[:16])
        with self.assertRaisesRegex(ValueError, 'OFFS'):
            C.read_paa(bytes(b), 0xff05)

    def test_empty(self):
        with self.assertRaisesRegex(ValueError, 'PAA_SIZE'):
            C.read_paa(b'', 0xff05)

    def test_replaced_output_or_source(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'source.png'
            p.write_bytes(b'original')
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            p.write_bytes(b'different')
            with self.assertRaisesRegex(ValueError, 'HASH'):
                C.pin(p, h)

    def fixture(self, base):
        root = base/'output'
        for folder in ['png', 'paa', 'logs/m_000_000_lca', 'work/m_000_000_lca']:
            (root/folder).mkdir(parents=True, exist_ok=True)
        name = 'm_000_000_lca.png'
        png = (NATIVE/name).read_bytes()
        (root/'png'/name).write_bytes(png)
        (root/'paa/m_000_000_lca.paa').write_bytes(self.paa)
        row = {'scope': 'common', 'dest': 'layers/'+name, 'sha256': hashlib.sha256(png).hexdigest(), 'bytes': len(png)}
        for arm in ['control', 'candidate']:
            target = base/'stage'/arm/'root'/row['dest']
            target.parent.mkdir(parents=True)
            target.write_bytes(png)
        manifest = base/'manifest.json'
        manifest.write_text(json.dumps({'files': [row]}))
        c = {'tools': [], 'scripts': [], 'c1b': {'path': str(manifest), 'sha256': hashlib.sha256(manifest.read_bytes()).hexdigest()},
             'source_stage': str(base/'stage'), 'prior_work': str(base/'absent'), 'converter': 'fixture-converter'}
        private = root/'work/m_000_000_lca'
        rec = {'command': [c['converter'], str(root/'png'/name), str(root/'paa/m_000_000_lca.paa')],
               'rc': 0, 'reason': None, 'seconds': 1, 'cwd': str(private), 'env_extra': {'TEMP': str(private), 'TMP': str(private)}}
        for stream in ['stdout', 'stderr']:
            path = root/'logs/m_000_000_lca'/stream
            path.write_bytes(b'')
            rec[stream] = {'path': str(path), 'sha256': hashlib.sha256(b'').hexdigest()}
        report = {'status': 'CONVERTED_UNVERIFIED', 'source_postcheck': True, 'tools_postcheck': True,
                  'records': [{'source': row, 'paa': {'sha256': hashlib.sha256(self.paa).hexdigest()}, 'receipt': rec}]}
        (root/'report.json').write_text(json.dumps(report))
        return c, root, report

    def test_complete_consumer_and_negative_catalogs(self):
        for change in ['none', 'record', 'paa', 'png', 'output', 'empty']:
            with self.subTest(change=change), tempfile.TemporaryDirectory() as d:
                c, root, report = self.fixture(Path(d))
                if change == 'record':
                    report['records'] = []
                    (root/'report.json').write_text(json.dumps(report))
                if change == 'paa': (root/'paa/m_000_000_lca.paa').unlink()
                if change == 'png': (root/'png/m_000_000_lca.png').write_bytes(b'changed')
                if change == 'output': (root/'paa/m_000_000_lca.paa').write_bytes(b'changed')
                if change == 'empty':
                    p = Path(c['c1b']['path'])
                    p.write_text('{"files": []}')
                    c['c1b']['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
                if change == 'none':
                    C.consume(c, root)
                    self.assertEqual(json.loads((root/'consumer.json').read_text())['files'], 1)
                else:
                    with self.assertRaisesRegex(ValueError, 'CATALOG|INVENTORY|HASH'):
                        C.consume(c, root)

    def test_main_thread_error_stops_launch_queue(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/'new'
            rows = [{'dest': f'm_000_{i:03d}_lca.png', 'bytes': 1, 'sha256': 'pin'} for i in range(100)]
            launched = []
            def dump(path, value):
                if path.name == 'progress.json':
                    raise OSError('injected progress failure')
            def read(path, cap=1, until=0, copy=None):
                if copy is not None: copy.write_bytes(b'x')
                return {'bytes': 1, 'sha256': 'pin'}
            def run(args, cwd, out, seconds, rss, env_extra=None):
                launched.append(args)
                out.mkdir(parents=True)
                for name in ['stdout', 'stderr']: (out/name).write_bytes(b'')
                time.sleep(.002)
                return {'rc': 0, 'reason': None, 'stdout': {'path': str(out/'stdout')}, 'stderr': {'path': str(out/'stderr')}}
            core = types.SimpleNamespace(need=C.require, guard=lambda p: None, pincheck=lambda x: None,
                                         dump=dump, read_hash=read, proc_run=run)
            cfg = {'tools': [{'path': 'fixture'}], 'scripts': [], 'output': str(root),
                   'source_stage': d, 'converter': 'fixture'}
            with patch.object(P, 'load_core', return_value=core), patch.object(P, 'catalog', return_value=rows), patch.object(P, 'source_check'):
                with self.assertRaisesRegex(ValueError, 'CONVERSION_INCOMPLETE'):
                    P.prepare(cfg)
            self.assertLess(len(launched), 80, 'pending work must stop after the failure at item 64')


if __name__ == '__main__':
    unittest.main()
