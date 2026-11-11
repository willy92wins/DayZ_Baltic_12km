"""Small independent coordinates/values, including information lost by centimetre ASC."""
import importlib.util
from pathlib import Path
import struct
import unittest

import numpy as np

spec = importlib.util.spec_from_file_location('bridge', Path(__file__).with_name('precise_bridge.py'))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


class PreciseTests(unittest.TestCase):
    def setUp(self):
        self.asc = b'ncols 4\nnrows 3\nxllcorner 200000\nyllcorner 0\ncellsize 6\nNODATA_value -9999\n1.0000 2.0000 3.0000 4.0000 \n5.0000 6.0000 7.0000 8.0000 \n9.0000 10.0000 11.0000 12.0000 \n'
        self.values = np.array([[9, 10, 11, 12], [5, 6, 7, 8], [1, 2, 3, 4]], dtype='<f4')
        self.base = self.wrp(b'1WZD', self.values)
        self.master = self.wrp(b'0WZD', self.values)

    def wrp(self, magic, values):
        # Tail intentionally opaque: bridge must leave source metadata alone.
        return struct.pack('<4s4If', magic, 4, 3, 4, 3, 6) + values.astype('<f4').tobytes() + b'SOURCE-MATERIALS-AND-OBJECTS'

    def edited(self, j, i, delta):
        values = self.values.copy()
        values[j, i] += delta
        return self.wrp(b'1WZD', values)

    def run_case(self, candidate, roi=(0, 0, 18, 12), **kw):
        return b.derive(self.asc, self.base, candidate, self.master, roi, **kw)

    def test_identity_preserves_source_bytes(self):
        layer, asc, wrp = self.run_case(self.base)
        self.assertEqual(layer['status'], 'NO_EFFECTIVE_HEIGHT_DELTA')
        self.assertEqual(asc, self.asc)
        self.assertEqual(wrp, self.master)

    def test_submillimetre_delta_and_asymmetric_north_coordinate(self):
        layer, asc, wrp = self.run_case(self.edited(2, 1, 0.0003), (6, 12, 6, 12))
        self.assertEqual(asc, self.asc.replace(b'2.0000', b'2.000300', 1))
        self.assertEqual((layer['entries'][0]['row_from_north'], layer['entries'][0]['col_from_west']), (0, 1))
        self.assertEqual(struct.unpack_from('<f', wrp, 24 + (2 * 4 + 1) * 4)[0], np.float32(2.0003))

    def test_negative_delta(self):
        layer, asc, wrp = self.run_case(self.edited(0, 3, -0.2345))
        self.assertEqual(asc, self.asc.replace(b'12.0000', b'11.765500'))
        self.assertLess(float(layer['entries'][0]['delta_m_exact']), 0)
        self.assertEqual(wrp[24 + 12 * 4:], self.master[24 + 12 * 4:])

    def test_tiny_outside_roi_rejected(self):
        with self.assertRaisesRegex(ValueError, 'outside authorized ROI'):
            self.run_case(self.edited(0, 0, .0003), (6, 12, 6, 12))

    def test_tiny_baseline_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError, 'baseline does not match complete'):
            b.derive(self.asc, self.edited(0, 0, .0003), self.base, self.master, (0, 0, 18, 12))

    def test_nonheight_change_rejected(self):
        with self.assertRaisesRegex(ValueError, 'outside height block'):
            self.run_case(self.base[:-1] + b'!')

    def test_nonfinite_rejected(self):
        with self.assertRaisesRegex(ValueError, 'heights invalid'):
            self.run_case(self.edited(0, 0, float('nan')))

    def test_invalid_roi_rejected(self):
        with self.assertRaisesRegex(ValueError, 'ROI invalid'):
            self.run_case(self.base, (float('nan'), 0, 1, 1))

    def test_amplitude_rejected(self):
        with self.assertRaisesRegex(ValueError, 'amplitude limit'):
            self.run_case(self.edited(0, 0, .25), max_delta=.2)

    def test_source_master_mismatch_rejected(self):
        master = self.wrp(b'0WZD', self.values + .001)
        with self.assertRaisesRegex(ValueError, 'master does not match ASC'):
            b.derive(self.asc, self.base, self.base, master, (0, 0, 18, 12))


if __name__ == '__main__':
    unittest.main(verbosity=2)
