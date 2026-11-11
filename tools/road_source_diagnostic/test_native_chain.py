import copy
import importlib.util
from pathlib import Path
import unittest
import struct
import json

spec = importlib.util.spec_from_file_location('chain', Path(__file__).with_name('native_chain.py'))
chain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chain)


class ChainTests(unittest.TestCase):
    def setUp(self):
        self.tools = {role: {'path': 'C:/tools/'+role+'.exe', 'sha256': role}
                      for role in ('binarize', 'binmake', 'cfgfile', 'cfgconvert', 'image', 'conhost')}
        self.command = ['C:/tools/binarize.exe', '-silent']
        self.mapping = {'E:/copy/one.rvmat': {'output': 'E:/output/one.rvmat', 'role': 'cfgfile'}}
        self.validate = chain.validator(self.tools, self.command, self.mapping)
        self.root = self.row('binarize', self.command, 'root', None)
        self.validate(self.root, [])
        self.make = self.row('binmake', ['C:/tools/binmake.exe', 'E:/copy/one.rvmat', 'E:/output/one.rvmat'], 'make', 'root')

    def row(self, role, argv, key, parent):
        return {'exe': self.tools[role]['path'], 'image_sha256': role,
                'argv': argv, 'cwd': 'C:/tools', 'key': key, 'parent_key': parent,
                'exit_code': None}

    def test_bound_conversion(self):
        self.validate(self.make, [self.root])
        cfg = self.row('cfgfile', ['C:/tools/cfgfile.exe', '-bin', '-dst', 'E:/output/one.rvmat', 'E:/copy/one.rvmat'], 'cfg', 'make')
        self.validate(cfg, [self.root, self.make])

    def test_source_destination_and_image_negatives(self):
        for index, value in [(1, 'E:/copy/two.rvmat'), (2, 'E:/output/../outside.rvmat')]:
            bad = copy.deepcopy(self.make)
            bad['argv'][index] = value
            with self.assertRaisesRegex(ValueError, 'RESOURCE_BINDING'):
                self.validate(bad, [self.root])
        bad = copy.deepcopy(self.make)
        bad['image_sha256'] = 'modified'
        with self.assertRaisesRegex(ValueError, 'IMAGE_SHA'):
            self.validate(bad, [self.root])

    def test_cfg_parent_and_option_negatives(self):
        self.validate(self.make, [self.root])
        cfg = self.row('cfgfile', ['C:/tools/cfgfile.exe', '-txt', '-dst', 'E:/output/one.rvmat', 'E:/copy/one.rvmat'], 'cfg', 'make')
        with self.assertRaisesRegex(ValueError, 'CFG_ARGV'):
            self.validate(cfg, [self.root, self.make])
        cfg['argv'][1] = '-bin'
        cfg['argv'][-1] = 'E:/copy/two.rvmat'
        with self.assertRaisesRegex(ValueError, 'CONVERTER_PARENT_BINDING'):
            self.validate(cfg, [self.root, self.make])
        cfg['parent_key'] = 'root'
        with self.assertRaisesRegex(ValueError, 'CONVERTER_PARENT'):
            self.validate(cfg, [self.root, self.make])

    def test_alias_and_duplicate_negative(self):
        data = b'class CfgWorlds { class CAWorld; class BalticRoadPivotLab: CAWorld {}; };\r\n'
        result = chain.alias_config(data)
        reversed_delta = result.replace(b'\tclass baltic_trial: BalticRoadPivotLab {};\r\n', b'')
        reversed_delta = reversed_delta.replace(b'class DefaultWorld;\r\n\tclass CAWorld: DefaultWorld {};', b'class CAWorld;')
        self.assertEqual(reversed_delta, data)
        self.assertTrue(result.endswith(b'class baltic_trial: BalticRoadPivotLab {};\r\n};\r\n'))
        with self.assertRaisesRegex(ValueError, 'CONFIG_ANCHOR'):
            chain.alias_config(result)

    def test_incomplete_trace_rejected(self):
        with self.assertRaisesRegex(ValueError, 'TRACE_FAILURE'):
            chain.consume_trace({'reason': None, 'rc': 0, 'all_exited': False}, {})

    def test_missing_converter_or_resource_rejected(self):
        root = dict(self.root, observed_at=1, exited_at=2, exit_code=0)
        r = {'reason': None, 'rc': 0, 'all_exited': True, 'processes': [root], 'events': {'3': 1, '5': 1}}
        with self.assertRaisesRegex(ValueError, 'NO_CONVERSIONS'):
            chain.consume_trace(r, self.mapping)
        self.validate(self.make, [self.root])
        make = dict(self.make, observed_at=1, exited_at=2, exit_code=0)
        r['processes'].append(make); r['events'] = {'3': 2, '5': 2}
        with self.assertRaisesRegex(ValueError, 'CONVERTER_PAIR'):
            chain.consume_trace(r, self.mapping)

    def test_real_and_prefixed_world_errors(self):
        baseline = Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/preconverted-control/process/control/stderr').read_text()
        self.assertGreater(len(chain.missing_world(baseline)), 0)
        self.assertEqual(len(chain.missing_world("No entry 'bin\\config.bin/CfgWorlds.baltic_trial'.")), 1)
        self.assertEqual(chain.missing_world("No entry '/CfgWorlds/DefaultWorld.cloudObject'."), [])
        self.assertEqual(chain.missing_world("No entry '/CfgWorlds/baltic_trial.cloudObject'."), [])
        self.assertEqual(len(chain.missing_sound_map("No entry '/CfgWorlds/baltic_trial.SoundMapValues'.")), 1)
        self.assertEqual(len(chain.missing_world('No entry bin\\config.bin/CfgWorlds.baltic_trial.')), 1)
        for sep in ('.','/','\\'):
            line = "No entry '/CfgWorlds/baltic_trial"+sep+"SoundMapValues'."
            self.assertEqual(chain.missing_world(line), [])
            self.assertEqual(len(chain.missing_sound_map(line)), 1)

    def test_preconverted_texture_has_only_one_route(self):
        routes = chain.resource_routes(Path('E:/copy'), Path('E:/out'), ['one.png','one.paa'])
        self.assertEqual(set(routes), {str(Path('E:/copy/one.paa'))})
        self.assertEqual(next(iter(routes.values()))['role'], 'copy')
        with self.assertRaisesRegex(ValueError, 'ROUTE_COLLISION'):
            chain.resource_routes(Path('E:/copy'), Path('E:/out'), ['one.png','one.tga'])

    def test_large_vanilla_copy_uses_manifest_size(self):
        base = Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
        helper = base/'direct-native-execution/execution-source/probe_direct.py'
        spec = importlib.util.spec_from_file_location('frozen_copy_reader', helper)
        core = importlib.util.module_from_spec(spec); spec.loader.exec_module(core)
        manifest = core.load('E:/DayZ-Baltic-Build/shape-repair-20261025/road-c1b-local-author-20261029/contract.json',
                             'b7d335883f33629f8e9fc1f1b98018dadb2cb95541a33a643f6805a3bcb3d1c6')
        rel = 'dz/surfaces/data/terrain/cp_gravel_nopx.paa'
        expected = next(x for x in manifest['files'] if x['dest'] == rel)
        src = base/'world-inheritance-control/work/control/root'/rel
        dest = base/'world-inheritance-control/output/control/temp'/rel
        self.assertGreater(expected['bytes'], 4194304)
        self.assertEqual(chain.check_copy(core, src, dest, [expected['bytes'],expected['sha256']])['sha256'], expected['sha256'])
        with self.assertRaisesRegex(ValueError, 'NATIVE_COPY_CHANGED'):
            chain.check_copy(core, src, dest, [expected['bytes'],'0'*64])

    def test_independent_source_material_fixture(self):
        name = b'x\\one.rvmat\0'
        data = (struct.pack('<4s4If', b'0WZD', 1, 1, 2, 2, 6) + b'\0'*16 + b'\0'*2 +
                struct.pack('<III', 2, 0, len(name)) + name + struct.pack('<I', 0))
        self.assertEqual(chain.material_refs(data), {'x/one.rvmat'})
        with self.assertRaises((ValueError, struct.error)):
            chain.material_refs(data[:-2])

    def test_real_native_trace_and_missing_resource(self):
        root = Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/binmake-chain-fixture-r2')
        r = json.loads((root/'events/completion.json').read_bytes())
        mapping = {str(root/'fixture.rvmat'): {'output': str(root/'output/fixture.rvmat'), 'role': 'cfgfile'}}
        self.assertEqual(chain.consume_trace(r, mapping)['external_operations'], 1)
        with self.assertRaisesRegex(ValueError, 'UNDECLARED_CONVERSION'):
            chain.consume_trace(r, {})

    def test_copy_rule_needs_no_converter(self):
        resources = chain.resource_routes(Path('E:/copy'), Path('E:/output'), ['one.paa'])
        validate = chain.validator(self.tools, self.command, resources)
        root = dict(self.root, observed_at=1, exited_at=2, exit_code=0)
        make = self.row('binmake', ['C:/tools/binmake.exe', 'E:/copy/one.paa', 'E:/output/one.paa'], 'copy', 'root')
        validate(make, [self.root])
        make.update(observed_at=1, exited_at=2, exit_code=0)
        receipt = {'reason': None, 'rc': 0, 'all_exited': True, 'events': {'3': 2, '5': 2}, 'processes': [root, make]}
        self.assertEqual(chain.consume_trace(receipt, resources)['external_operations'], 1)
        wrong = self.row('cfgfile', ['C:/tools/cfgfile.exe','-bin','-dst','E:/output/one.paa','E:/copy/one.paa'], 'bad', 'copy')
        make['exit_code'] = None
        with self.assertRaisesRegex(ValueError, 'CONVERTER_ROLE'):
            validate(wrong, [self.root, make])

    def test_image_cpp_and_model_routes(self):
        for rel, role, ext, args in [
            ('one.png', 'image', '.paa', lambda a,b:[a,b]),
            ('one.tga', 'image', '.paa', lambda a,b:[a,b]),
            ('one.cpp', 'cfgconvert', '.bin', lambda a,b:['-bin','-dst',b,a]),
            ('one.p3d', 'binarize', '.p3d', lambda a,b:['-o',b,a])]:
            resources = chain.resource_routes(Path('E:/copy'), Path('E:/output'), [rel])
            validate = chain.validator(self.tools, self.command, resources)
            src, dest = 'E:/copy/'+rel, 'E:/output/'+str(Path(rel).with_suffix(ext))
            make = self.row('binmake', ['C:/tools/binmake.exe',src,dest], 'make', 'root')
            validate(make, [self.root])
            child = self.row(role, [self.tools[role]['path'], *args(src,dest)], 'child', 'make')
            validate(child, [self.root, make])

    def test_candidate_requires_final_supervisor_and_pins(self):
        pins = dict.fromkeys(chain.FROZEN_FILES, 'sha')
        previous = {'status': 'WORLD_BINDING_AND_NATIVE_CHAIN_VERIFIED', 'execution_pins': pins}
        outer = {'status': previous['status'], 'supervisor': {'rc': 0, 'reason': None, 'owned_retired': True},
                 'report': {'sha256': 'receipt'}}
        chain.require_completed_control(previous, outer, 'receipt', pins)
        for field, value in [('rc', 15), ('reason', 'TIMEOUT'), ('owned_retired', False)]:
            bad = copy.deepcopy(outer); bad['supervisor'][field] = value
            with self.assertRaisesRegex(ValueError, 'CONTROL_SUPERVISOR'):
                chain.require_completed_control(previous, bad, 'receipt', pins)
        with self.assertRaisesRegex(ValueError, 'CONTROL_FIRST'):
            chain.require_completed_control(dict(previous, status='POSTCHECK_PENDING'), outer, 'receipt', pins)
        with self.assertRaisesRegex(ValueError, 'CONTROL_SOURCE_CHANGED'):
            chain.require_completed_control(previous, outer, 'receipt', {'debug_process.py': 'sha'})


if __name__ == '__main__':
    unittest.main()
