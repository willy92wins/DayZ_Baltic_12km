"""Literal-format fixtures and named corruptions, separate from the parser."""
import copy
import hashlib
import importlib.util
import math
from pathlib import Path
import struct
import tempfile
import time
import unittest

import numpy as np

HERE = Path(__file__).parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE/(name+'.py'))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


reader, lzo, consumer = module('reader'), module('lzo_prefix'), module('consume')
P = struct.pack
MATRICES = [(1, 0, 0, 0, 1, 0, 0, 0, 1, 10, 20, 30),
            (0, 0, 1, 0, 1, 0, -1, 0, 0, 40, 50, 60)]


def fixture(count=1):
    names = [b'dz/roads/a.p3d', b'dz/roads/b.p3d'][:count]
    materials = [b'terrain/a.rvmat', b'terrain/b.rvmat']
    dims = P('<4If', 2, 2, 4, 4, 48)
    heights = P('<16f', *range(1, 17))
    src = bytearray(b'0WZD'+dims+heights+P('<4H', 1, 2, 1, 2)+P('<II', 3, 0))
    for name in materials:
        src += P('<I', len(name))+name+P('<I', 0)
    for i, name in enumerate(names):
        src += P('<12fII', *MATRICES[i], 101+i, len(name))+name
    src += P('<12fII', math.nan, *([0]*11), 9999, 0)
    b = bytearray(bytes.fromhex('4f5052572000000030464e450100000000')+dims)
    b += b'\0'*10+P('<I', 0)  # geography, sound, no mountains
    at = {'material_leaf': len(b)+1}
    b += b'\0'+P('<HH', 1, 2)
    image = P('<4sIII', b'ENFI', 1, 4, 4)
    b += P('<I', len(image))+image
    at['heights'] = len(b)
    b += heights+P('<I', 3)+b'\0\0'
    for name in materials:
        b += name+b'\0\0'
    b += P('<I', count)
    for name in names:
        b += name+b'\0'
    b += P('<I', 0)
    at['object_offsets'] = len(b)+1
    b += b'\0'*5
    at['object_size'] = len(b)
    b += P('<I', count*64)
    at['map_offsets'] = len(b)+1
    b += b'\0'*5
    at['map_size'] = len(b)
    b += P('<I', count*40)+b'\0'*20+P('<I', 100+count if count else 0)
    road = bytearray(P('<I', count))
    for i, name in enumerate(names):
        road += P('<H6f', 2, 1, 2, 3, 4, 5, 6)+b'\0\1'+P('<II', 700+i, 0x80003000)+name+b'\0'+P('<12f', *MATRICES[i])
    road += b'\0'*12
    b += P('<I', len(road))
    at['road'] = len(b)
    b += road
    at['objects'] = len(b)
    for i in range(count):
        b += P('<II12fII', 101+i, i, *MATRICES[i], 2, 0)
    at['map'] = len(b)
    for i in range(count):
        b += P('<II8f', 32, 101+i, 0, 0, 1, 0, 0, 1, 1, 1)
    return bytes(src), bytes(b), at


class ConsumerTests(unittest.TestCase):
    def parse(self, source, compiled, ids):
        deadline = time.monotonic()+10
        return reader.compare(reader.source(source, deadline), reader.compiled(compiled, deadline), ids)

    def mutation(self, field, fmt, value, error, delta=0, count=1):
        src, raw, at = fixture(count)
        b = bytearray(raw)
        struct.pack_into(fmt, b, at[field]+delta, value)
        with self.assertRaisesRegex(ValueError, error):
            self.parse(src, b, list(range(101, 101+count)))

    def test_zero_and_two_objects(self):
        for count in (0, 2):
            with self.subTest(count=count):
                src, b, _ = fixture(count)
                r = self.parse(src, b, list(range(101, 101+count)))
                self.assertEqual(r['vertices'], 16)
                self.assertEqual(r['material_cells'], 4)
                self.assertEqual(r['roadnet_instances'], list(range(101, 101+count)))

    def test_invalid_header_and_eof(self):
        src, b, _ = fixture()
        for changed in (b[:4]+P('<I', 31)+b[8:], b[:-1], b+b'X'):
            with self.subTest(length=len(changed)), self.assertRaises(ValueError):
                self.parse(src, changed, [101])

    def test_changed_height(self):
        self.mutation('heights', '<f', 8.0, 'HEIGHTS_CHANGED', delta=12)

    def test_changed_material_grid(self):
        self.mutation('material_leaf', '<H', 2, 'MATERIAL_GRID_CHANGED')

    def test_material_index_outside_table(self):
        self.mutation('material_leaf', '<H', 3, 'MATERIAL_INDEX')

    def test_material_name_changed(self):
        src, b, _ = fixture()
        with self.assertRaisesRegex(ValueError, 'MATERIAL_TABLE_CHANGED'):
            self.parse(src, b.replace(b'terrain/a.rvmat', b'terrain/c.rvmat'), [101])

    def test_model_index_outside_table(self):
        self.mutation('objects', '<I', 1, 'OBJECT_ID_OR_MODEL', delta=4)

    def test_extra_unreferenced_model(self):
        src, raw, _ = fixture(1)
        b = bytearray(raw)
        i = b.index(b'dz/roads/a.p3d\0')
        struct.pack_into('<I', b, i-4, 2)
        b[i+15:i+15] = b'dz/x/extra.p3d\0'
        with self.assertRaisesRegex(ValueError, 'MODEL_TABLE'):
            self.parse(src, bytes(b), [101])

    def test_duplicate_id(self):
        self.mutation('objects', '<I', 101, 'DUPLICATE_ID', delta=64, count=2)

    def test_omitted_object(self):
        src, _, _ = fixture(2)
        _, b, _ = fixture(1)
        with self.assertRaisesRegex(ValueError, 'OBJECT_SET'):
            self.parse(src, b, [101, 102])

    def test_pose_changed(self):
        self.mutation('objects', '<f', 11, 'OBJECT_POSE_CHANGED', delta=44)

    def test_nan(self):
        self.mutation('objects', '<f', math.nan, 'MATRIX_FINITE', delta=8)
        self.mutation('heights', '<f', math.nan, 'HEIGHT_FINITE')

    def test_sizes(self):
        self.mutation('object_size', '<I', 63, 'OBJECT_SIZE')
        self.mutation('map_size', '<I', 39, 'MAP_INFO_SIZE')

    def test_offsets(self):
        self.mutation('object_offsets', '<I', 128, 'OBJECT_OFFSETS')
        self.mutation('map_offsets', '<I', 80, 'MAP_OFFSETS')

    def test_map_info(self):
        self.mutation('map', '<I', 31, 'MAP_INFO_PROFILE')
        self.mutation('map', '<I', 700, 'MAP_INFO_PROFILE', delta=4)

    def test_road_binding(self):
        src, b, _ = fixture()
        # Unique path appears in model table and Roadnet; change only Roadnet.
        mark=b.rfind(b'dz/roads/a.p3d')
        changed=b[:mark]+b'dz/roads/c.p3d'+b[mark+len(b'dz/roads/a.p3d'):]
        with self.assertRaisesRegex(ValueError, 'ROAD_INSTANCE_BINDING'):
            self.parse(src, changed, [101])

    def test_road_coordinates_finite(self):
        self.mutation('road', '<f', math.nan, 'ROAD_FINITE', delta=6)

    def test_packed_road_id_is_opaque(self):
        src, b, at = fixture()
        changed=bytearray(b)
        struct.pack_into('<I', changed, at['road']+4+2+24+2, 0xabcdef01)
        result=self.parse(src, changed, [101])
        self.assertEqual(result['roads'][0]['packed_id_words'][0], 0xabcdef01)

    def test_tree_patterns_and_depth(self):
        r=reader.Reader(b'\0'+bytes([10,20,30,40]), time.monotonic()+5)
        np.testing.assert_array_equal(r.tree(1,2,2), [[10,20],[30,40]])
        data=b'\1'+P('<H',0)+b''.join(P('<HH',i*10+1,i*10+2) for i in range(16))
        r=reader.Reader(data,time.monotonic()+5)
        np.testing.assert_array_equal(r.tree(2,4,4), [[1,2,11,12],[41,42,51,52],[81,82,91,92],[121,122,131,132]])
        with self.assertRaisesRegex(ValueError,'TREE_DEPTH'):
            reader.Reader(b'\1\xff\xff'*20,time.monotonic()+5).tree(4,1,1)

    def test_lzo_literal_prefix_and_zero_run(self):
        literal=b'\x14abc\x11\0\0'
        self.assertEqual(lzo.decompress(literal+b'next-block',3),(b'abc',7))
        zeros=b'\x02'+b'\0'*5+b'\x20'+b'\0'*256+b'\xda\0\0\x11\0\0'
        self.assertEqual(lzo.decompress(zeros,65536),(b'\0'*65536,269))

    def test_lzo_rejects_truncation_overflow_distance_and_end(self):
        for data,size in [(b'',3),(b'\x14abc\x11\0',3),(b'\x14abc\x11\0\0',2),
                          (b'\x40\0',3),(b'\x14abc\x12\0\0',3),(b'\x14abc\x11\0\0',4)]:
            with self.subTest(data=data),self.assertRaises(ValueError):lzo.decompress(data,size)

    def test_lzo_deadline_during_expansion(self):
        zeros=b'\x02'+b'\0'*5+b'\x20'+b'\0'*256+b'\xda\0\0\x11\0\0'
        calls = []
        def check():
            calls.append(1)
            if len(calls) == 5:
                raise ValueError('EXPIRED_DURING_MATCH')
        with self.assertRaisesRegex(ValueError, 'EXPIRED_DURING_MATCH'):
            lzo.decompress(zeros, 65536, check)

    def test_pinned_loader_never_reads_source_again(self):
        # Disk modules have no such attributes: only the supplied snapshot can
        # produce this value, regardless of a changed source or stale .pyc.
        data = {HERE.resolve()/'lzo_prefix.py': b'value = 43\n',
                HERE.resolve()/'reader.py': b'value = lzo.value + 1\n'}
        self.assertEqual(consumer.load_reader(data).value, 44)

    def test_pin_and_deadline(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'input';p.write_bytes(b'abc')
            row={'path':str(p),'bytes':3,'sha256':hashlib.sha256(b'abc').hexdigest()}
            self.assertEqual(consumer.read_pin(row,time.monotonic()+5),b'abc')
            wrong=copy.deepcopy(row);wrong['sha256']='0'*64
            with self.assertRaisesRegex(ValueError,'PIN'):consumer.read_pin(wrong,time.monotonic()+5)
            with self.assertRaisesRegex(ValueError,'DEADLINE'):consumer.read_pin(row,time.monotonic()-1)
            p.write_bytes(b'abcd')
            with self.assertRaisesRegex(ValueError,'PIN_SIZE'):consumer.read_pin(row,time.monotonic()+5)

    def test_consumer_requires_complete_code_pins(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError,'CODE_SET'):
                consumer.consume({'schema':'baltic-oprw32-pilot-v1','code':[]},Path(temp)/'new','0'*64)

    def test_consumer_never_reuses_output(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError,'CONSUMED'):
                consumer.consume({'schema':'baltic-oprw32-pilot-v1'},Path(temp),'0'*64)


if __name__ == '__main__':
    unittest.main()
