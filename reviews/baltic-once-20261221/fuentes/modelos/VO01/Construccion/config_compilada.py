from juego import *
import re
stage=BOX/'native/stage'/PRE
native_pbo=OUT/('@'+PRE)/'Addons'/(PRE+'.pbo')
s=io.BytesIO(native_pbo.read_bytes())
def name():return b''.join(iter(lambda:s.read(1),b'\0')).decode()
assert name()=='';s.read(20)
while name():name()
sizes=[]
while True:
 path=name();method,orig,off,ts,n=struct.unpack('<5I',s.read(20))
 if not path:break
 sizes.append((path,n))
entries={path:s.read(n) for path,n in sizes}
assert entries[PRE+'.p3d']==(stage/(PRE+'.p3d')).read_bytes()==(BOX/'native/compiled'/(PRE+'.p3d')).read_bytes()
assert entries['config.bin']==(stage/'config.bin').read_bytes()
tmp=BOX/'native/clases.cpp';native([TOOLS/'CfgConvert/CfgConvert.exe','-txt','-dst',tmp,stage/'config.bin'])
cpp=tmp.read_text(encoding='utf-8-sig')
assert re.search(r'class\s+Land_BLT_Once_VO01\s*:\s*HouseNoDestruct',cpp)
assert PRE+'.p3d' in cpp and 'DZ_Structures' in cpp and 'DZ_Data' in cpp
p=OUT/'Verificacion.json';q=json.loads(p.read_text());q['cfg_vehicle_and_p3d_read_from_pbo']=True
log=(BOX/'native/motor.log').read_text(encoding='utf8',errors='replace')
q['native_shadow_messages']=[line for line in log.splitlines() if 'shadows disabled' in line.lower()]
assert 'cannot load surface info' not in log.lower()
assert q['levels'][3]['faces']==911
p.write_text(json.dumps(q,indent=2))

