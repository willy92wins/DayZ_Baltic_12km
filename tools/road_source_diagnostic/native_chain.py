"""Exact installed BinMake rules for the derived Baltic 0/3 fixture."""
import os
from pathlib import Path
import re
import struct

FROZEN_FILES = {'debug_process.py', 'native_chain.py', 'probe_world_binding.py',
                'run_world_binding.py', 'native-pins.json'}


def missing_world(text):
    return re.findall(r'No entry\b[^\r\n]*?\bCfgWorlds[./\\]baltic_trial(?=$|[^\w./\\]|[./\\](?!\w))', text, re.I | re.M)


def missing_sound_map(text):
    return re.findall(r'No entry\b[^\r\n]*CfgWorlds[./\\]baltic_trial[./\\](?:SoundMapValues|soundMapAttenCoef)\b', text, re.I)


def resource_routes(project, output, relative_paths):
    rules = {'.paa': ('.paa', 'copy'), '.pac': ('.pac', 'copy'),
             '.rvmat': ('.rvmat', 'cfgfile'), '.bimpas': ('.bimpas', 'cfgfile'),
             '.bisurf': ('.bisurf', 'cfgfile'), '.cpp': ('.bin', 'cfgconvert'),
             '.png': ('.paa', 'image'), '.tga': ('.paa', 'image'), '.p3d': ('.p3d', 'binarize')}
    result = {}
    paths = {str(Path(x)).casefold() for x in relative_paths}
    for rel in relative_paths:
        suffix = Path(rel).suffix.lower()
        if suffix in ('.png', '.tga') and str(Path(rel).with_suffix('.paa')).casefold() in paths:
            continue  # validated preconverted PAA is the sole allowed writer
        if suffix in rules:
            target_ext, role = rules[suffix]
            result[str(project/rel)] = {'output': str((output/rel).with_suffix(target_ext)), 'role': role}
    require(len({norm(x['output']) for x in result.values()}) == len(result), 'ROUTE_COLLISION')
    return result


def require_completed_control(previous, outer, report_sha, pins):
    require(previous['status'] == outer['status'] == 'WORLD_BINDING_AND_NATIVE_CHAIN_VERIFIED', 'CONTROL_FIRST')
    rec = outer['supervisor']
    require(rec['rc'] == 0 and rec['reason'] is None and rec['owned_retired'] and
            outer['report']['sha256'] == report_sha, 'CONTROL_SUPERVISOR')
    require(previous['execution_pins'] == pins and FROZEN_FILES <= set(pins), 'CONTROL_SOURCE_CHANGED')


def check_copy(core, src, dest, expected):
    size, sha = expected
    require(0 < size <= 67108864, 'COPY_MANIFEST_SIZE')
    a, b = core.read_hash(src, size), core.read_hash(dest, size)
    require((a['bytes'], a['sha256']) == (size, sha) == (b['bytes'], b['sha256']), 'NATIVE_COPY_CHANGED')
    return b


def material_refs(data):
    """Read source 0WZD material names, not a compiled-geometry decoder."""
    magic, tx, tz, nx, nz, cell = struct.unpack_from('<4s4If', data)
    require(magic == b'0WZD' and 0 < tx*tz <= 67108864 and
            0 < nx*nz <= 67108864, 'SOURCE_HEADER')
    pos = 24 + nx*nz*4 + tx*tz*2
    count = struct.unpack_from('<I', data, pos)[0]
    pos += 4
    require(0 < count <= 20000, 'MATERIAL_COUNT')
    result = set()
    for _ in range(count):
        fields = 0
        while True:
            length = struct.unpack_from('<I', data, pos)[0]
            pos += 4
            if not length:
                break
            fields += 1
            require(fields <= 16 and 0 < length <= 4096 and pos+length <= len(data), 'MATERIAL_LENGTH')
            name = data[pos:pos+length].decode('ascii').rstrip('\0').replace('\\', '/').lower()
            require(name.endswith('.rvmat') and not name.startswith('/') and
                    '..' not in name.split('/') and ':' not in name, 'MATERIAL_PATH')
            result.add(name)
            pos += length
    require(bool(result), 'EMPTY_MATERIALS')
    return result


def norm(path, cwd=None):
    path = str(path)
    if path.startswith('\\??\\'):
        path = path[4:]
    if cwd and not os.path.isabs(path):
        path = os.path.join(cwd, path)
    return os.path.normpath(os.path.abspath(path)).casefold()


def require(value, code):
    if not value:
        raise ValueError(code)


def alias_config(data):
    require(data.count(b'class CfgWorlds') == 1 and
            data.count(b'class BalticRoadPivotLab: CAWorld') == 1 and
            data.count(b'class CAWorld;') == 1 and b'class baltic_trial' not in data, 'CONFIG_ANCHOR')
    data = data.replace(b'class CAWorld;', b'class DefaultWorld;\r\n\tclass CAWorld: DefaultWorld {};')
    at = data.rfind(b'};')
    require(at > 0 and not data[at+2:].strip(), 'CONFIG_END')
    # Caller binds this input to the complete sealed C1B SHA first.
    return data[:at] + b'\tclass baltic_trial: BalticRoadPivotLab {};\r\n' + data[at:]


def validator(tools, command, resources, root_role='binarize'):
    """resources contains exact absolute source -> output pairs, not prefixes."""
    mapping = {norm(a): {'output': norm(b['output']), 'role': b['role']} for a, b in resources.items()}
    by_path = {norm(v['path']): (k, v['sha256']) for k, v in tools.items()}

    def validate(row, prior):
        found = by_path.get(norm(row['exe']))
        require(found is not None, 'UNEXPECTED_IMAGE')
        role, sha = found
        require(row['image_sha256'] == sha, 'IMAGE_SHA')
        row['role'] = role
        argv = row['argv']
        require(norm(argv[0], row['cwd']) == norm(row['exe']), 'ARGV_IMAGE')
        if not prior:
            require(role == root_role and argv == command, 'ROOT_COMMAND')
        else:
            parent = next((p for p in prior if p['key'] == row['parent_key']), None)
            require(parent is not None and parent['exit_code'] is None, 'PARENT')
            if role == 'conhost':
                require(len(argv) == 2 and re.fullmatch(r'0x[0-9a-fA-F]+', argv[1]), 'CONHOST_ARGV')
                return
            if role == 'binmake':
                require(parent['role'] == 'binarize', 'BINMAKE_PARENT')
            elif role in ('cfgfile', 'cfgconvert', 'image', 'binarize'):
                require(parent['role'] == 'binmake', 'CONVERTER_PARENT')
                rule = mapping[norm(parent['argv'][1])]
                require(rule['role'] == role, 'CONVERTER_ROLE')
                if role in ('cfgfile', 'cfgconvert'):
                    require(len(argv) == 5 and argv[1:3] == ['-bin', '-dst'], 'CFG_ARGV')
                    src, dst = argv[4], argv[3]
                elif role == 'image':
                    require(len(argv) == 3, 'IMAGE_ARGV')
                    src, dst = argv[1], argv[2]
                else:
                    require(len(argv) == 4 and argv[1] == '-o', 'BINARIZE_CHILD_ARGV')
                    src, dst = argv[3], argv[2]
                require(norm(src) == norm(parent['argv'][1]) and norm(dst) == rule['output'], 'CONVERTER_PARENT_BINDING')
                return
            else:
                raise ValueError('UNEXPECTED_CHILD_ROLE')
        if role == 'binmake':
            require(len(argv) == 3 and norm(argv[1]) in mapping and
                    mapping[norm(argv[1])]['output'] == norm(argv[2]), 'RESOURCE_BINDING')
            row['resource_rule'] = mapping[norm(argv[1])]['role']
    return validate


def consume_trace(receipt, resources):
    require(receipt['reason'] is None and receipt['rc'] == 0 and receipt['all_exited'], 'TRACE_FAILURE')
    rows = receipt['processes']
    require(receipt['events'].get('3') == receipt['events'].get('5') == len(rows), 'EVENT_COMPLETENESS')
    require(len({x['key'] for x in rows}) == len(rows), 'DUPLICATE_IDENTITY')
    require(all(x['exit_code'] == 0 for x in rows), 'CHILD_EXIT')
    require(all(x['observed_at'] <= x['exited_at'] for x in rows), 'EVENT_ORDER')
    require({x['role'] for x in rows} <= {'binarize', 'binmake', 'cfgfile', 'cfgconvert', 'image', 'conhost'}, 'TRACE_ROLES')
    makes = [x for x in rows if x['role'] == 'binmake']
    require(bool(makes), 'NO_CONVERSIONS')
    converted = [norm(x['argv'][1]) for x in makes]
    allowed = {norm(a): {'output': norm(b['output']), 'role': b['role']} for a, b in resources.items()}
    require(set(converted) <= set(allowed), 'UNDECLARED_CONVERSION')
    converters = [x for x in rows if x['parent_key'] is not None and x['role'] not in ('binmake', 'conhost')]
    used = set()
    for make in makes:
        rule = allowed[norm(make['argv'][1])]
        require(norm(make['argv'][2]) == rule['output'], 'CONVERTER_BINDING')
        children = [x for x in converters if x['parent_key'] == make['key']]
        require(len(children) == (0 if rule['role'] == 'copy' else 1), 'CONVERTER_PAIR')
        if rule['role'] == 'copy':
            continue
        child = children[0]
        require(child['role'] == rule['role'], 'CONVERTER_ROLE')
        used.add(child['key'])
    require(used == {x['key'] for x in converters}, 'UNPAIRED_CONVERTER')
    return {'status': 'OBSERVED_NATIVE_CHAIN_VERIFIED', 'processes': len(rows),
            'external_operations': len(converted), 'distinct_resources': len(set(converted)),
            'roles': {role: sum(x['role'] == role for x in rows) for role in sorted({x['role'] for x in rows})}}
