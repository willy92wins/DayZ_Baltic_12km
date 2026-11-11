"""Real native copy/config/image rule checks; no production writes."""
from pathlib import Path
import importlib.util
import hashlib
import json
import subprocess
from PIL import Image

HERE = Path(__file__).parent
BASE = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111')


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE/(name+'.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    debug, chain = load('debug_process'), load('native_chain')
    root = BASE/'binmake-routes-fixture'
    root.mkdir(exist_ok=False)
    pins = json.loads((HERE/'native-pins.json').read_bytes())
    tools = {k: v for k, v in pins.items() if k != 'rules'}
    for row in pins.values():
        assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest() == row['sha256']
    (root/'one.paa').write_bytes((BASE/'texture-inputs/paa/s_000_000_lco.paa').read_bytes())
    (root/'one.rvmat').write_bytes(b'ambient[]={1,0.5,0.25,1};\n')
    (root/'one.cpp').write_bytes(b'class KnownFixture {value=42;};\n')
    Image.new('RGB', (16,16), (35,77,105)).save(root/'one.png')
    Image.new('RGB', (16,16), (35,77,105)).save(root/'two.tga')
    (root/'out').mkdir()
    paths=['one.paa','one.rvmat','one.cpp','one.png','two.tga']
    # PNG and PAA deliberately get separate output folders to avoid overwrites.
    results=[]
    for index,name in enumerate(paths):
        dest=root/'out'/str(index);dest.mkdir()
        resources=chain.resource_routes(root,dest,[name])
        src=str(root/name);target=Path(resources[src]['output'])
        command=[pins['binmake']['path'],src,str(target)]
        r=debug.run(command,Path(command[0]).parent,root/('events-'+str(index)),30,
                    chain.validator(tools,command,resources,root_role='binmake'))
        verdict=chain.consume_trace(r,resources)
        assert target.is_file() and target.stat().st_size > 4
        role=resources[src]['role']
        if role=='copy':assert target.read_bytes()==Path(src).read_bytes()
        if role in ('cfgfile','cfgconvert'):
            txt=root/('readback-'+str(index)+'.txt')
            p=subprocess.run([pins['cfgconvert']['path'],'-txt','-dst',str(txt),str(target)],
                             capture_output=True,timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
            assert p.returncode==0
            assert ('0.25' if role=='cfgfile' else '42') in txt.read_text()
        results.append({'source':name,'trace':verdict,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
    (root/'result.json').write_text(json.dumps({'status':'NATIVE_RULE_FIXTURES_VERIFIED','results':results},indent=2))
    print(json.dumps({'status':'NATIVE_RULE_FIXTURES_VERIFIED','rules':len(results)}))


if __name__=='__main__':main()
