"""Finish only the FILE_CAP readback on saved, completed native outputs.

No native launches, no edits to the consumed control or its original report.
The snapshot/inputs contract is external to this reader and pinned on argv.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

BASE = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111')
HERE = Path(__file__).parent


def module(path, sha):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError('MODULE_PIN')
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    exec(compile(data, str(path), 'exec'), m.__dict__)
    return m


def main(contract_path, pin):
    start = time.monotonic()
    core = module(BASE/'direct-native-execution/execution-source/probe_direct.py',
                  'cea6312ce4ccdfad4950471fd4f061271ef0865586335ff933e535d4c3c90e39')
    contract = core.load(contract_path, pin)
    for row in contract['inputs'].values():
        core.pincheck(row)
    chain = module(HERE/'native_chain.py', contract['chain_sha256'])
    frozen = BASE/'world-inheritance-execution/execution-source'
    frozen_pins = core.load(contract['inputs']['execution_pins']['path'], contract['inputs']['execution_pins']['sha256'])
    probe = module(frozen/'probe_world_binding.py', frozen_pins['probe_world_binding.py'])
    report = core.load(contract['inputs']['report']['path'], contract['inputs']['report']['sha256'])
    outer = core.load(contract['inputs']['outer']['path'], contract['inputs']['outer']['sha256'])
    receipt = core.load(contract['inputs']['trace']['path'], contract['inputs']['trace']['sha256'])
    inputs = core.load(contract['inputs']['manifest']['path'], contract['inputs']['manifest']['sha256'])
    native_pins = core.load(frozen/'native-pins.json', frozen_pins['native-pins.json'])
    c = core.load(BASE/'direct-native-execution/execution-source/contract.json',
                  'dae5b481d698f84b19acd207ead5a5fd91b3a3b7c1d01a7146e2c0805ddbac48')
    core.need(report['status'] == 'INCONCLUSIVE' and report['reason'] == 'Stop:FILE_CAP' and
              report['source']['status'] == report['working']['status'] == 'MATCH' and
              report['installed_inputs'] == 'UNCHANGED' and report['outside_logs_unchanged'] and
              report['world_binding_error_count'] == report['sound_map_error_count'] == 0 and
              report['material_outputs']['count'] == 4775, 'NOT_THE_READBACK_FAILURE')
    core.need(outer['status'] == 'INCONCLUSIVE' and outer['supervisor']['rc'] == 2 and
              outer['supervisor']['reason'] is None and outer['supervisor']['owned_retired'] and
              outer['report']['sha256'] == contract['inputs']['report']['sha256'], 'SUPERVISOR_FAILURE')
    root = BASE/'world-inheritance-control'
    project, output = root/'work/control/root', root/'output/control/temp'
    c['root'] = c['prepared_root'] = str(root)
    core.need(receipt['command'] == core.direct_command(c, 'control') and
              receipt['raw_command'] == core.raw_native_command(c, 'control') and
              receipt['cwd'] == str(project), 'NATIVE_COMMAND')
    destinations = chain.resource_routes(project, output, inputs)
    trace = chain.consume_trace(receipt, destinations)
    until = start+180
    source = Path(c['source_stage'])/'control/root'
    probe.scan(core, source, core.expected(c)['control'], until)
    probe.scan(core, project, inputs, until)
    # Rebuild the complete input expectations from the pinned original + texture verdict.
    expected = dict(core.expected(c)['control'])
    tex = core.load(BASE/'texture-execution/execution-source/contract.json', probe.TEXTURE_SHA)
    texrun = json.loads((BASE/'texture-execution/run/result.json').read_bytes())
    verdict = core.load(Path(tex['output'])/'consumer.json', texrun['consumer']['sha256'])
    texture_results = {row['name']: row for row in verdict['results']}
    for rel in list(expected):
        if rel.endswith('.png'):
            name = Path(rel).name
            path = Path(tex['output'])/'paa'/Path(name).with_suffix('.paa')
            row = core.read_hash(path, 4194304, until)
            core.need(row['sha256'] == texture_results[name]['paa_sha256'], 'TEXTURE_PIN')
            expected[Path(rel).with_suffix('.paa').as_posix()] = [row['bytes'], row['sha256']]
    config_rel = c['prefix']+'/config.cpp'
    original_config = (source/config_rel).read_bytes()
    core.need(hashlib.sha256(original_config).hexdigest() == expected[config_rel][1], 'CONFIG_SOURCE')
    derived = chain.alias_config(original_config)
    expected[config_rel] = [len(derived), hashlib.sha256(derived).hexdigest()]
    core.need(set(expected) == set(inputs) and all(tuple(v) == tuple(inputs[k]) for k,v in expected.items()), 'INPUT_MANIFEST')
    for row in [*native_pins.values(), *c['tools'].values(), *tex['tools']]:
        core.pincheck(row, until)
    core.pincheck(report['artifact'], until)
    material_manifest = core.load(report['material_outputs']['manifest']['path'],
                                  report['material_outputs']['manifest']['sha256'])
    names = chain.material_refs((project/c['prefix']/'baltic_trial.wrp').read_bytes())
    expected_materials = {chain.norm(output/name) for name in names}
    core.need(len(material_manifest) == len(names) and
              {chain.norm(row['path']) for row in material_manifest} == expected_materials, 'MATERIAL_MANIFEST')
    for row in material_manifest:
        core.pincheck(row, until)
        with Path(row['path']).open('rb') as f:
            core.need(f.read(4) == b'\x00raP', 'MATERIAL_FORMAT')
    copies=[]
    copied_sources=set()
    for row in receipt['processes']:
        core.need(time.monotonic() < until, 'CONSUMER_BUDGET')
        if row.get('resource_rule') == 'copy':
            src,dest=map(Path,row['argv'][1:])
            rel=src.relative_to(project).as_posix()
            core.need(chain.norm(dest) == chain.norm(destinations[str(src)]['output']), 'COPY_OUTPUT')
            copies.append(chain.check_copy(core,src,dest,inputs[rel]))
            copied_sources.add(chain.norm(src))
    core.need(len(copies) == 2059, 'COPY_COUNT')
    required_paas={chain.norm(project/Path(rel).with_suffix('.paa')) for rel in inputs if rel.endswith('.png')}
    core.need(required_paas <= copied_sources, 'PRECONVERTED_OUTPUT_MISSING')
    for row in report['logs']:
        core.pincheck(row, until)
    text='\n'.join(core.log_text(row['path']) for row in report['logs'])
    core.need(not chain.missing_world(text) and not chain.missing_sound_map(text), 'WORLD_INHERITANCE')
    for row in contract['inputs'].values():
        core.pincheck(row, until)
    core.need(time.monotonic() < until, 'CONSUMER_BUDGET')
    dest=BASE/'world-inheritance-control-consumed'
    dest.mkdir(exist_ok=False)
    core.dump(dest/'copies.json',copies)
    result={'status':'SAVED_CONTROL_OUTPUTS_VERIFIED','terrain_acceptance':False,
            'previous_status_preserved':'INCONCLUSIVE:Stop:FILE_CAP','native_relaunched':False,
            'source_report':contract['inputs']['report'],'native_trace':contract['inputs']['trace'],
            'input_manifest':contract['inputs']['manifest'],'artifact':report['artifact'],
            'c1b_sha256':c['c1b']['sha256'],'texture_contract_sha256':probe.TEXTURE_SHA,
            'native_pins':native_pins,'trace':trace,'materials':len(material_manifest),'byte_identical_copies':len(copies),
            'source_and_working':'MATCH','seconds':time.monotonic()-start,'contract_sha256':pin}
    core.dump(dest/'result.json',result)
    print(json.dumps({'status':result['status'],'copies':len(copies),'seconds':result['seconds']}),flush=True)


if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2])
