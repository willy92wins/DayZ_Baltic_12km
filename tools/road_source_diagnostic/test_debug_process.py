"""Actual Windows processes; independent counters in fixture outputs."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('debug_process', HERE/'debug_process.py')
debug = importlib.util.module_from_spec(spec)
spec.loader.exec_module(debug)
PYTHON = sys._base_executable
OUT = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111/debug-observer-tests')
OUT.mkdir(exist_ok=True)


class DebugTests(unittest.TestCase):
    def run_fixture(self, code, seconds=30, validate=None):
        root = Path(tempfile.mkdtemp(prefix='fixture-', dir=OUT))
        script = root/'fixture.py'
        script.write_text(code, encoding='utf-8')
        return debug.run([PYTHON, '-I', '-B', str(script)], root, root/'events', seconds,
                         validate or (lambda row, prior: None)), root

    def test_burst_and_grandchild(self):
        code = ('import subprocess,sys\n'
                'for n in range(40):\n'
                ' subprocess.run([sys.executable,"-I","-B","-c","print(42)",str(n)],check=True)\n'
                'subprocess.run([sys.executable,"-I","-B","-c",'
                '\'import subprocess,sys;subprocess.run([sys.executable,"-I","-B","-c","print(99)","grandchild"],check=True)\'],check=True)\n')
        r, root = self.run_fixture(code)
        self.assertIsNone(r['reason'], r)
        self.assertEqual(r['rc'], 0)
        self.assertTrue(r['all_exited'])
        processes = [p for p in r['processes'] if Path(p['exe']).name.lower() == 'python.exe']
        self.assertEqual(r['events']['3'], r['events']['5'])
        self.assertEqual(r['events']['3'], len(r['processes']))
        self.assertEqual(len(processes), 43)
        self.assertEqual((root/'events/stdout').read_text().splitlines(), ['42']*40+['99'])
        self.assertEqual({x['argv'][-1] for x in processes[1:41]}, {str(x) for x in range(40)})
        self.assertTrue(all(x['image_sha256'] and x['exit_code'] == 0 for x in r['processes']))
        self.assertEqual(processes[-1]['parent_key'], processes[-2]['key'])

    def test_nonzero_preserved(self):
        r, _ = self.run_fixture('raise SystemExit(7)')
        self.assertEqual(r['rc'], 7)
        self.assertTrue(r['all_exited'])

    def test_timeout_retires_children(self):
        r, _ = self.run_fixture('import subprocess,sys,time\nsubprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"])\ntime.sleep(60)', seconds=2)
        self.assertEqual(r['reason'], 'TIMEOUT')
        self.assertTrue(r['all_exited'], r)
        self.assertEqual(sum(Path(p['exe']).name.lower() == 'python.exe' for p in r['processes']), 2)

    def test_reject_before_child_side_effect(self):
        def reject(row, prior):
            if prior and Path(row['exe']).name.lower() == 'python.exe':
                raise ValueError('UNEXPECTED_CHILD')
        r, root = self.run_fixture('import subprocess,sys\nsubprocess.run([sys.executable,"-c","open(\'unwanted\',\'w\').write(\'bad\')"])', validate=reject)
        self.assertIn('UNEXPECTED_CHILD', r['reason'])
        self.assertTrue(r['all_exited'], r)
        self.assertFalse((root/'unwanted').exists())


if __name__ == '__main__':
    unittest.main()
