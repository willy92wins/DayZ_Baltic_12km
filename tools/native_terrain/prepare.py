"""Freeze source inputs and create a new mission; existing map packages read only."""
from pathlib import Path
import sys,uuid,zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
def main():
    need(not MISSION.exists(),'MISSION_EXISTS');out=ROOT/'prepared';out.mkdir(exist_ok=True);need(not any(out.iterdir()),'PREPARED_NOT_EMPTY')
    domain,d=source_domain();api=read(HERE/'api-bindings.json',API_SHA)
    inputs=[pin(HERE/'discovery.json'),pin(HERE/'api-bindings.json'),*d['pins'],*api['files']]
    for r in inputs:check(r)
    before=read(BASE/'native-bridges-20261112/prepared/contract-r3.json','86e3c88c0915941d76127543fff4d0aeeddf65fe7c9a8186eb607b92c8b22f62')
    previous=read(BASE/'native-bridges-20261112/deployment-r3.json','6a882f215f1f3354737bc5b853464f0d37aff35f63019ef9a85045a9ece1979a');packages=[r for r in previous['deployed'] if r['path'].endswith('.pbo')]
    need(len(packages)==3 and all(Path(r['path']).parent==MOD/'Addons' for r in packages),'PACKAGE_DOMAIN')
    originals=[]
    for r in packages:
        check(r);matches=[v for v in before['inputs'] if Path(v['path']).name==Path(r['path']).name and v['sha256']==r['sha256']]
        need(len(matches)==1,'ORIGINAL_PACKAGE');check(matches[0]);originals.append(matches[0])
    runtime=[previous['bridge']]
    for folder in (DAYZ,Path('E:/SteamLibrary/steamapps/common/DayZ Exp')):
        p=folder/'dta/scripts.pbo';need(sha(p)==api['pbo_sha256'],'RUNTIME_SCRIPTS');runtime.append(pin(p))
    for r in runtime:check(r)
    nonce=str(uuid.uuid4());inp={'m_Nonce':nonce,'m_World':'baltictrial','m_Points':domain['points']}
    dump(out/'terrain-input.json',inp)
    with (out/'init.c').open('xb') as f:f.write((Path(__file__).resolve().parent/'init.c').read_bytes())
    inputs.extend([pin(out/'terrain-input.json'),pin(out/'init.c')]);rows=[]
    with zipfile.ZipFile(out/'backup.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for i,r in enumerate(inputs):
            name=f'{i:03d}/'+Path(r['path']).name;z.write(r['path'],name);rows.append({**r,'member':name})
    dump(out/'backup.json',{'archive':pin(out/'backup.zip'),'rows':rows})
    with zipfile.ZipFile(out/'backup.zip') as z:
        need(len(z.infolist())==len(rows),'BACKUP_DOMAIN')
        for r in rows:
            with z.open(r['member']) as f:need(hashlib.file_digest(f,'sha256').hexdigest()==r['sha256'],'BACKUP_BYTES')
    contract={'schema':'baltic-native-terrain-v1','nonce':nonce,'world':'baltictrial','tolerance_m':TOL,**domain,'inputs':inputs,'packages':packages,'original_packages':originals,'runtime':runtime,'mission':str(MISSION),'mod':str(MOD),'init_sha256':sha(out/'init.c'),'input_sha256':sha(out/'terrain-input.json')}
    dump(out/'contract.json',contract);MISSION.mkdir(exist_ok=False);deployed=[]
    for name in ('init.c','terrain-input.json'):
        with (MISSION/name).open('xb') as f:f.write((out/name).read_bytes())
        need(sha(MISSION/name)==sha(out/name),'MISSION_COPY');deployed.append(pin(MISSION/name))
    for r in inputs+packages+originals+runtime:check(r)
    dump(ROOT/'deployment.json',{'status':'DEPLOYED_NOT_RUN','contract':pin(out/'contract.json'),'mission':deployed,'packages':packages,'originals':originals,'runtime':runtime})
    print(json.dumps({'status':'DEPLOYED_NOT_RUN','points':len(domain['points']),'cells':len(domain['cells']),'nonce':nonce,'contract_sha256':sha(out/'contract.json')}))
if __name__=='__main__':main()
