"""Pack only the verified native pilot tree; never rebuild WRP or vanilla assets."""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import time
import types

BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
ROOT=BASE/'runtime-pivot-20261112'
PREFIX='dayz_baltic_12km_dev/tb/narva_trial'
BANK=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin/PboUtils/FileBank.exe')


def need(value,reason):
    if not value:raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2)


def pin(path):
    data=path.read_bytes()
    return {'path':str(path),'bytes':len(data),'sha256':digest(data)}


def archive(raw):
    need(21<len(raw)<=268435456,'PBO_SIZE')
    pos=0;rows=[];props={};names=set()
    def string():
        nonlocal pos
        end=raw.index(b'\0',pos,min(pos+513,len(raw)))
        value=raw[pos:end].decode('ascii');pos=end+1
        return value
    while True:
        name=string()
        need(pos+20<=len(raw),'PBO_TRUNCATED')
        method,original,reserved,stamp,size=struct.unpack_from('<5I',raw,pos);pos+=20
        if not name:
            if method==0x56657273:
                while True:
                    key=string()
                    if not key:break
                    need(key not in props and len(props)<32,'PBO_PROPERTY')
                    props[key]=string()
                continue
            need(method==original==reserved==stamp==size==0,'PBO_TABLE_END')
            break
        name=name.replace('\\','/').lower()
        need(method==0 and original in (0,size) and size<=67108864,'PBO_METHOD')
        need(name not in names and len(rows)<10000 and not name.startswith('/') and ':' not in name and all(p not in ('','.','..') for p in name.split('/')),'PBO_NAME')
        names.add(name);rows.append((name,size))
    entries={}
    for name,size in rows:
        need(pos+size<=len(raw)-21,'PBO_PAYLOAD')
        data=raw[pos:pos+size];pos+=size
        entries[name]=(size,digest(data))
    need(pos+21==len(raw) and raw[pos]==0 and hashlib.sha1(raw[:pos]).digest()==raw[pos+1:],'PBO_FOOTER')
    return props,entries


def main():
    helper=BASE/'oprw32-consumer-execution/execution-source/consume.py'
    data=helper.read_bytes()
    need(digest(data)=='eb1f1e41fbd0047ec2563429bdb88dbc482274db0c515bab2803a83d962abb8c','READER_PIN')
    core=types.ModuleType('pinned_reader');core.__file__=str(helper)
    exec(compile(data,str(helper),'exec'),core.__dict__)
    start=time.monotonic();deadline=start+360
    pins=[]
    def read(row):
        need(type(row['bytes']) is int and 0<=row['bytes']<=268435456,'INPUT_CAP')
        value=core.read_pin(row,deadline,row['bytes']);pins.append(row)
        return value
    def load(path,sha):
        return json.loads(read({'path':str(path),'bytes':path.stat().st_size,'sha256':sha}))
    cdata=load(BASE/'oprw32-consumer-execution/consumed/result.json','620a8085c193172749346b034752f564c04af6138c9a74e22f0828d8a738ed57')
    need(cdata['status']=='COMPILED_PILOT_DATA_VERIFIED','SEMANTIC_GATE')
    pair=load(BASE/'world-native-pair.json','c0a25664156c58c8c8022640c023078efb898d338cad688fbd5df9f751ddd678')
    reports={}
    for arm in ('control','candidate'):
        path=BASE/('world-inheritance-'+arm)/'report.json'
        row=next(x for x in pair['evidence'] if Path(x['path'])==path)
        reports[arm]=json.loads(read(row))
    recovered=load(BASE/'world-inheritance-control-consumed/result.json','bdeef16cce9247800d7d7cd9e9bb5311454b8445b37fe33d1fbc1bc9a1950ca9')
    inputs=json.loads(read(recovered['input_manifest']))
    # Same derived alias config was parsed/read back before both native builds.
    config_hash='89efa789279f60e9bee89f0e9e40428a703fc2ca75edcd2adbb408743cdebfdb'
    need(pin(BANK)['sha256']==json.loads((ROOT/'tool-pins.json').read_bytes())['filebank_sha256'],'FILEBANK_PIN')
    bank_pin=pin(BANK)
    out=ROOT/'packages-r1';out.mkdir(exist_ok=False)
    output_rows=[];reference=None
    for index,arm in enumerate(('control','candidate')):
        arm_start=time.monotonic()
        src=BASE/('world-inheritance-'+arm)/'output'/arm/'temp'/PREFIX
        stage=out/arm/'stage/narva_trial';stage.mkdir(parents=True)
        addons=out/arm/'Addons';addons.mkdir()
        material_rows=json.loads(read(reports[arm]['material_outputs']['manifest']))
        expected={Path(r['path']).relative_to(src).as_posix():r for r in material_rows}
        need(len(expected)==4775,'MATERIAL_COUNT')
        for name,(size,sha) in inputs.items():
            if name.startswith(PREFIX+'/') and name.endswith('.paa'):
                rel=name[len(PREFIX)+1:]
                need(rel not in expected,'ENTRY_COLLISION')
                expected[rel]={'path':str(src/rel),'bytes':size,'sha256':sha}
        need(len(expected)==6823,'ASSET_COUNT')
        expected['baltic_trial.wrp']=pair['artifacts'][index]
        need({p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file()}==set(expected),'SOURCE_INVENTORY')
        config_path=BASE/('world-inheritance-'+arm)/'alias.bin'
        expected['config.bin']={'path':str(config_path),'bytes':1271,'sha256':config_hash}
        table={}
        for name,row in expected.items():
            need(time.monotonic()-arm_start<180,'ARM_BUDGET')
            data=read(row)
            dest=stage/name;dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as f:f.write(data)
            table[name]=(len(data),digest(data))
        common={k:v for k,v in table.items() if k!='baltic_trial.wrp'}
        need(reference is None or common==reference,'PAIR_PACKAGE_INPUTS')
        reference=common
        cmd=[str(BANK),'-property','prefix='+PREFIX.replace('/','\\'),'-property','product=dayz ugc','-dst',str(addons),str(stage)]
        completed=subprocess.run(cmd,cwd=out/arm,capture_output=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
        (out/arm/'filebank.stdout').write_bytes(completed.stdout)
        (out/arm/'filebank.stderr').write_bytes(completed.stderr)
        need(completed.returncode==0,'FILEBANK_RC')
        package=addons/'narva_trial.pbo'
        props,actual=archive(package.read_bytes())
        need(props.get('prefix')==PREFIX.replace('/','\\') and actual==table,'PACKED_PARITY')
        output_rows.append({'arm':arm,'package':pin(package),'entries':len(actual),'seconds':time.monotonic()-arm_start})
    for row in pins:core.read_pin(row,deadline,row['bytes'])
    need(pin(BANK)==bank_pin,'FILEBANK_CHANGED')
    save(out/'result.json',{'status':'PACKAGED_PAIR_VERIFIED','arms':output_rows,'inputs':pins,
                           'filebank':bank_pin,'common_entries':len(reference),'seconds':time.monotonic()-start,
                           'runtime_acceptance':False})
    print(json.dumps({'status':'PACKAGED_PAIR_VERIFIED','seconds':time.monotonic()-start,'arms':output_rows}))


if __name__=='__main__':main()
