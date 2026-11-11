"""Observe an actual installed BinMake conversion, then decode with CfgConvert."""
from pathlib import Path
import hashlib
import importlib.util
import json
import subprocess
import time

HERE = Path(__file__).parent
BASE = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111')
TOOLS = Path(r'C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    debug, chain = load('debug_process'), load('native_chain')
    root = BASE/'binmake-chain-fixture-r2'
    root.mkdir(exist_ok=False)
    paths = {'binarize': TOOLS/'Binarize/binarize.exe', 'binmake': TOOLS/'BinMake/binMake.exe',
             'cfgfile': TOOLS/'CfgConvert/CfgConvertFileChange.exe',
             'conhost': Path('C:/Windows/System32/conhost.exe')}
    pins = {k: {'path': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                'bytes': p.stat().st_size} for k, p in paths.items()}
    rules = TOOLS/'BinMake/binMakeRules.txt'
    pins['rules'] = {'path': str(rules), 'sha256': hashlib.sha256(rules.read_bytes()).hexdigest(),
                     'bytes': rules.stat().st_size}
    (root/'pins.json').write_text(json.dumps(pins, indent=2))
    source = root/'fixture.rvmat'
    source.write_bytes(b'ambient[]={1,0.5,0.25,1};\nclass Stage1 {texture="fixture\\known.paa";};\n')
    target = root/'output/fixture.rvmat'
    target.parent.mkdir()
    command = [str(paths['binmake']), str(source), str(target)]
    observe = {k: v for k, v in pins.items() if k != 'rules'}
    resources = {str(source): {'output': str(target), 'role': 'cfgfile'}}
    result = debug.run(command, TOOLS/'BinMake', root/'events', 30,
                       chain.validator(observe, command, resources, root_role='binmake'))
    verdict = chain.consume_trace(result, resources)
    converter = TOOLS/'CfgConvert/CfgConvert.exe'
    readback = root/'decoded.cpp'
    proc = subprocess.run([str(converter), '-txt', '-dst', str(readback), str(target)],
                          cwd=root, timeout=15, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    text = readback.read_text()
    chain.require(proc.returncode == 0 and target.read_bytes().startswith(b'\x00raP')
                  and 'fixture\\known.paa' in text and '0.25' in text, 'NATIVE_READBACK')
    verdict.update(readback=text, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                   binary_sha256=hashlib.sha256(target.read_bytes()).hexdigest())
    (root/'result.json').write_text(json.dumps(verdict, indent=2))
    print(json.dumps(verdict))


if __name__ == '__main__':
    main()
