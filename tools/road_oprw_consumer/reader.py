"""Complete bounded traversal of the observed Baltic OPRW32 pilot profile.

No float/ID/string searching locates sections. ENFI contents and the two packed
Roadnet identifier words are preserved without claiming their interpretation.
"""
import hashlib
import math
from pathlib import Path
import struct
import time
import types

import numpy as np

# The pinned consumer injects its already verified module. Standalone fixtures
# compile source bytes directly too, never accepting a cached .pyc instead.
if 'lzo' not in globals():
    lzo_path = Path(__file__).with_name('lzo_prefix.py')
    lzo = types.ModuleType('lzo_prefix')
    exec(compile(lzo_path.read_bytes(), str(lzo_path), 'exec'), lzo.__dict__)

PREFIX = bytes.fromhex('4f5052572000000030464e450100000000')


def require(value, reason):
    if not value:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def path_name(raw, extension):
    text = raw.decode('ascii').rstrip('\0').replace('\\', '/').lower()
    require(text.endswith(extension) and not text.startswith('/') and ':' not in text
            and '\0' not in text and '..' not in text.split('/'), 'RESOURCE_PATH')
    return text


class Reader:
    def __init__(self, data, deadline):
        require(0 < len(data) <= 67108864, 'FILE_SIZE')
        self.data = memoryview(data)
        self.pos = 0
        self.deadline = deadline

    def check(self):
        require(time.monotonic() < self.deadline, 'DEADLINE')

    def blob(self, size):
        self.check()
        require(0 <= size <= len(self.data)-self.pos, 'TRUNCATED')
        value = self.data[self.pos:self.pos+size]
        self.pos += size
        return value

    def take(self, fmt):
        value = struct.unpack(fmt, self.blob(struct.calcsize(fmt)))
        return value[0] if len(value) == 1 else value

    def u32(self):
        return self.take('<I')

    def string(self):
        start = self.pos
        while self.take('<B'):
            require(self.pos-start <= 512, 'STRING_CAP')
        return bytes(self.data[start:self.pos-1])

    def matrix(self):
        matrix = self.take('<12f')
        require(all(math.isfinite(v) for v in matrix), 'MATRIX_FINITE')
        return matrix

    def block(self, size):
        require(0 < size <= 33554432, 'BLOCK_SIZE')
        if size < 1024:
            return bytes(self.blob(size))
        self.check()
        data, used = lzo.decompress(self.data[self.pos:], size, self.check)
        self.blob(used)
        require(len(data) == size, 'BLOCK_LENGTH')
        return data

    def tree(self, element, cols, rows):
        # A leaf packs four bytes; coordinates select a 2x2, 2x1 or 1x1 pattern.
        lx, ly = {1: (2, 2), 2: (2, 1), 4: (1, 1)}[element]
        xbits, ybits = (cols-1).bit_length(), (rows-1).bit_length()
        levels = max(0, (xbits-(lx-1)+1)//2, (ybits-(ly-1)+1)//2)
        width, height = lx*4**levels, ly*4**levels
        require(width*height <= 16777216, 'TREE_ALLOCATION')
        array = np.empty((height, width), dtype='<u'+str(element))
        nodes = 0

        def leaf(x, y, w, h):
            values = np.frombuffer(self.blob(4), dtype=array.dtype).reshape(ly, lx)
            for iy in range(ly):
                for ix in range(lx):
                    array[y+iy:y+h:ly, x+ix:x+w:lx] = values[iy, ix]

        def node(x, y, w, h, depth):
            nonlocal nodes
            nodes += 1
            require(nodes <= 100000 and depth < levels and w % 4 == h % 4 == 0, 'TREE_DEPTH')
            flags = self.take('<H')
            cw, ch = w//4, h//4
            for i in range(16):
                cx, cy = x+(i % 4)*cw, y+(i//4)*ch
                if flags & (1 << i):
                    node(cx, cy, cw, ch, depth+1)
                else:
                    leaf(cx, cy, cw, ch)

        flag = self.take('<B')
        require(flag in (0, 1), 'TREE_FLAG')
        if flag:
            node(0, 0, width, height, 0)
        else:
            leaf(0, 0, width, height)
        return array[:rows, :cols].copy()


def dimensions(r):
    tx, tz, nx, nz, cell = r.take('<4If')
    require(all(0 < v <= 2048 and v & (v-1) == 0 for v in (tx, tz, nx, nz)), 'DIMENSIONS')
    require(tx*tz <= 1048576 and nx*nz <= 4194304 and math.isfinite(cell) and cell > 0, 'GRID_SIZE')
    return tx, tz, nx, nz, cell


def source(data, deadline):
    r = Reader(data, deadline)
    require(bytes(r.blob(4)) == b'0WZD', 'SOURCE_MAGIC')
    dims = dimensions(r)
    tx, tz, nx, nz, cell = dims
    heights = bytes(r.blob(nx*nz*4))
    require(np.isfinite(np.frombuffer(heights, dtype='<f4')).all(), 'HEIGHT_FINITE')
    indices = np.frombuffer(r.blob(tx*tz*2), dtype='<u2').reshape(tz, tx).copy()
    count = r.u32()
    require(1 <= count <= 65536, 'MATERIAL_COUNT')
    materials = []
    for i in range(count):
        names = []
        length = r.u32()
        while length:
            require(length <= 512 and len(names) < 8, 'MATERIAL_NAME')
            names.append(path_name(bytes(r.blob(length)), '.rvmat'))
            length = r.u32()
        require(len(names) == (0 if i == 0 else 1), 'SOURCE_MATERIAL_PROFILE')
        materials.append(tuple(names))
    require(int(indices.max()) < len(materials), 'MATERIAL_INDEX')
    objects = []
    while True:
        matrix = r.take('<12f')  # the terminal matrix contains NaN sentinels
        oid, length = r.take('<II')
        if length == 0:
            break
        require(0 < length <= 512 and len(objects) < 100000 and oid > 0, 'SOURCE_OBJECT')
        require(all(math.isfinite(x) for x in matrix), 'MATRIX_FINITE')
        objects.append({'id': oid, 'name': path_name(bytes(r.blob(length)), '.p3d'), 'matrix': matrix})
    require(r.pos == len(data), 'SOURCE_EOF')
    require(len({o['id'] for o in objects}) == len(objects), 'DUPLICATE_ID')
    return {'dims': dims, 'heights': heights, 'indices': indices, 'materials': materials, 'objects': objects}


def compiled(data, deadline):
    r = Reader(data, deadline)
    require(bytes(r.blob(len(PREFIX))) == PREFIX, 'OPRW_PROFILE')
    dims = dimensions(r)
    tx, tz, nx, nz, cell = dims
    sections = {}
    r.tree(2, tx, tz)
    r.tree(1, tx, tz)
    mountains = r.u32()
    require(mountains <= 65536, 'MOUNTAIN_COUNT')
    mountain_data = r.blob(mountains*12)
    require(np.isfinite(np.frombuffer(mountain_data, dtype='<f4')).all(), 'MOUNTAIN_FINITE')
    sections['material_grid'] = r.pos
    indices = r.tree(2, tx, tz)
    sections['image_size'] = r.pos
    image = r.block(r.u32())
    require(len(image) >= 16 and image[:8] == b'ENFI\x01\0\0\0' and
            struct.unpack_from('<II', image, 8) == (nx, nz), 'ENFI_PROFILE')
    sections['height_block'] = r.pos
    heights = r.block(nx*nz*4)
    require(np.isfinite(np.frombuffer(heights, dtype='<f4')).all(), 'HEIGHT_FINITE')
    sections['materials'] = r.pos
    count = r.u32()
    require(1 <= count <= 65536, 'MATERIAL_COUNT')
    materials = []
    for i in range(count):
        name = r.string()
        require(r.take('<B') == 0, 'MATERIAL_TRAILER')
        require(bool(name) == (i != 0), 'MATERIAL_DUMMY')
        materials.append((path_name(name, '.rvmat'),) if name else ())
    require(int(indices.max()) < count, 'MATERIAL_INDEX')
    sections['models'] = r.pos
    count = r.u32()
    require(count <= 100000, 'MODEL_COUNT')
    models = [path_name(r.string(), '.p3d') for _ in range(count)]
    require(len(set(models)) == len(models), 'DUPLICATE_MODEL')
    require(r.u32() == 0, 'ENTITY_PROFILE')
    offsets = r.tree(4, tx, tz)
    sections['object_size'] = r.pos
    object_size = r.u32()
    require(object_size % 64 == 0 and object_size//64 <= 100000, 'OBJECT_SIZE')
    map_offsets = r.tree(4, tx, tz)
    sections['map_size'] = r.pos
    map_size = r.u32()
    require(map_size % 40 == 0 and map_size//40 <= 100000, 'MAP_INFO_SIZE')
    persistent = r.block(tx*tz)
    subdiv = r.block(nx*nz)
    max_id = r.u32()
    road_size = r.u32()
    sections['roadnet'] = r.pos
    rr = Reader(r.blob(road_size), deadline)
    roads = []
    for cell_index in range(tx*tz):
        count = rr.u32()
        require(count <= 256 and len(roads)+count <= 100000, 'ROAD_COUNT')
        for _ in range(count):
            connections = rr.take('<H')
            require(0 < connections <= 16, 'CONNECTION_COUNT')
            points = [rr.take('<3f') for _ in range(connections)]
            require(all(math.isfinite(x) for point in points for x in point), 'ROAD_FINITE')
            types = list(rr.blob(connections))
            packed = rr.take('<II')
            name = path_name(rr.string(), '.p3d')
            matrix = rr.matrix()
            roads.append({'cell': cell_index, 'points': points, 'types': types,
                          'packed_id_words': packed, 'name': name, 'matrix': matrix})
    require(rr.pos == road_size, 'ROADNET_SIZE')
    sections['objects'] = r.pos
    objects = []
    for _ in range(object_size//64):
        oid, model = r.take('<II')
        require(oid > 0 and model < len(models), 'OBJECT_ID_OR_MODEL')
        matrix = r.matrix()
        tail = r.take('<II')
        objects.append({'id': oid, 'name': models[model], 'matrix': matrix, 'tail': tail})
    ids = {o['id'] for o in objects}
    require(len(ids) == len(objects), 'DUPLICATE_ID')
    require(set(models) == {o['name'] for o in objects}, 'MODEL_TABLE')
    require(max_id == max(ids, default=0), 'MAX_OBJECT_ID')
    require((offsets <= object_size).all() and (offsets % 64 == 0).all(), 'OBJECT_OFFSETS')
    sections['map_info'] = r.pos
    map_info = []
    for _ in range(map_size//40):
        kind, oid = r.take('<II')
        require(kind == 32 and oid in ids, 'MAP_INFO_PROFILE')
        bounds = r.take('<8f')
        require(all(math.isfinite(x) for x in bounds), 'MAP_INFO_FINITE')
        map_info.append({'type': kind, 'id': oid, 'bounds': bounds})
    require(len(map_info) == len(ids) and {v['id'] for v in map_info} == ids, 'MAP_INFO_IDS')
    require((map_offsets <= map_size).all() and (map_offsets % 40 == 0).all(), 'MAP_OFFSETS')
    require(r.pos == len(data), 'COMPILED_EOF')
    return {'dims': dims, 'heights': heights, 'indices': indices, 'materials': materials,
            'objects': objects, 'roads': roads, 'map_info': map_info, 'sections': sections,
            'opaque': {'image_sha256': digest(image), 'persistent_sha256': digest(persistent),
                       'subdiv_sha256': digest(subdiv)}}


def compare(want, got, ids):
    require(want['dims'] == got['dims'], 'GRID_CHANGED')
    require(want['heights'] == got['heights'], 'HEIGHTS_CHANGED')
    require(want['materials'] == got['materials'], 'MATERIAL_TABLE_CHANGED')
    require(np.array_equal(want['indices'], got['indices']), 'MATERIAL_GRID_CHANGED')
    source_by_id = {o['id']: o for o in want['objects']}
    compiled_by_id = {o['id']: o for o in got['objects']}
    require(set(source_by_id) == set(compiled_by_id) == set(ids) and len(ids) == len(set(ids)), 'OBJECT_SET')
    for oid, obj in source_by_id.items():
        other = compiled_by_id[oid]
        require(obj['name'] == other['name'] and obj['matrix'] == other['matrix'], 'OBJECT_POSE_CHANGED')
        require(other['tail'] == (2, 0), 'OBJECT_TAIL_PROFILE')
    # No proximity and no invented decoding of the packed Roadnet ID.
    linked = []
    for road in got['roads']:
        matches = [o['id'] for o in got['objects'] if o['name'] == road['name'] and o['matrix'] == road['matrix']]
        require(len(matches) == 1, 'ROAD_INSTANCE_BINDING')
        linked.append(matches[0])
    require(len(linked) == len(ids) and set(linked) == set(ids), 'ROAD_INSTANCE_SET')
    return {'status': 'SOURCE_COMPILED_PILOT_DATA_MATCH', 'vertices': len(want['heights'])//4,
            'height_sha256': digest(got['heights']), 'material_cells': int(got['indices'].size),
            'materials': len(got['materials']), 'object_ids': sorted(ids), 'objects': got['objects'],
            'roadnet_instances': linked, 'roads': got['roads'], 'map_info': got['map_info'],
            'sections': got['sections'], 'opaque_blocks': got['opaque'],
            'runtime_pivot_acceptance': False, 'visual_acceptance': False}
