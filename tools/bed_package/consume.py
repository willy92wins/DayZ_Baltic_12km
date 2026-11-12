"""Independent bounded reader of the real FileBank output and source package."""
from pathlib import Path
import hashlib,json,struct,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *

def parse(data):
    need(42<=len(data)<=32*1024**2,'PBO_SIZE')
    need(data[-21]==0 and data[-20:]==hashlib.sha1(data[:-21]).digest(),'PBO_FOOTER')
    end=len(data)-21;pos=0;table=[];properties={};seen=set();header=False
    def string():
        nonlocal pos
        n=data.find(b'\0',pos,min(pos+256,end));need(n>=0,'PBO_STRING');value=data[pos:n].decode('ascii');pos=n+1;return value
    while True:
        name=string();need(pos+20<=end,'PBO_RECORD');mime,original,reserved,timestamp,size=struct.unpack_from('<5I',data,pos);pos+=20
        if not name:
            if mime==0x56657273:
                need(not header and not table and not any((original,reserved,timestamp,size)),'PBO_HEADER');header=True
                while True:
                    key=string()
                    if not key:break
                    need(key not in properties and len(properties)<16,'PBO_PROPERTY');properties[key]=string()
                continue
            need(header and not any((mime,original,reserved,timestamp,size)),'PBO_TERMINATOR');break
        need(header and mime==0 and reserved==0 and original in (0,size),'PBO_ENCODING')
        key=name.replace('\\','/');need(not key.startswith('/') and ':' not in key and all(p not in ('','.','..') for p in key.split('/')),'PBO_PATH')
        need(key.casefold() not in seen and len(table)<256,'PBO_DUPLICATE_OR_COUNT');seen.add(key.casefold());table.append((key,size))
    entries={}
    for name,size in table:
        need(pos+size<=end,'PBO_PAYLOAD');entries[name]=data[pos:pos+size];pos+=size
    need(pos==end,'PBO_TRAILING');return properties,entries

def compare(before,after,replacements):
    props,a=parse(before);newprops,b=parse(after)
    need(props==newprops,'PROPERTY_CHANGED');need(a.keys()==b.keys(),'ENTRY_CENSUS')
    need(bool(replacements) and set(replacements)<=set(a),'TARGET_DOMAIN')
    changed={n for n in a if a[n]!=b[n]};need(changed==set(replacements),'CHANGE_DOMAIN')
    for name,expected in replacements.items():need(b[name]==expected,'TARGET_BYTES')
    return {'properties':props,'entries':len(a),'changed':sorted(changed),'unchanged':len(a)-len(changed),
            'payloads':{n:{'bytes':len(v),'sha256':digest(v)} for n,v in b.items()}}

def backup_domain(rows,expected,folder):
    need(len(rows)==len(expected) and {r['path'] for r in rows}==set(expected),'BACKUP_DOMAIN')
    need(len({r['backup'] for r in rows})==len(rows),'BACKUP_DUPLICATE')
    for r in rows:
        need(Path(r['backup']).parent==folder and Path(r['backup'])!=Path(r['path']),'BACKUP_LOCATION')
        need(r['sha256']==expected[r['path']],'BACKUP_IDENTITY')

def control_domain(candidate,control,changed):
    need(len(candidate)==len(control)==len(changed) and len({m['id'] for m in candidate})==len(candidate),'CONTROL_DOMAIN')
    a={m['id']:m['name'] for m in candidate};b={m['id']:m['name'] for m in control}
    need(len(b)==len(control) and a==b and {Path(n).name for n in b.values()}==set(changed),'CONTROL_DOMAIN')

def main(report):
    candidate,control=inputs();output=ROOT/'output/baltic_stream_pilot.pbo';source=BASELINE.read_bytes();result=output.read_bytes()
    need(digest(source)==BASELINE_SHA,'SOURCE_CHANGED');expected={Path(m['name']).name:Path(m['compiled']['path']).read_bytes() for m in candidate['models']}
    for m in candidate['models']:need(digest(expected[Path(m['name']).name])==m['compiled']['sha256'],'EXPECTED_PIN')
    checked=compare(source,result,expected);need(checked['entries']==202 and checked['unchanged']==194 and len(checked['changed'])==8,'PACKAGE_CENSUS')
    control_domain(candidate['models'],control['models'],checked['changed'])
    props,original=parse(source)
    for m in control['models']:need(digest(original[Path(m['name']).name])==m['compiled']['sha256'],'CONTROL_IDENTITY')
    need(checked['properties']=={'prefix':'baltic_stream_pilot','product':'dayz ugc'},'PREFIX')
    need(original['config.bin'].startswith(b'\0raP'),'CONFIG_FORMAT')
    done=json.loads((ROOT/'native-process/completion.json').read_bytes());command=[str(FILEBANK),'-property','prefix=baltic_stream_pilot','-property','product=dayz ugc','-dst',str(ROOT/'output'),str(ROOT/'stage/baltic_stream_pilot')]
    need(done['rc']==0 and done['reason'] is None and done['all_exited'] and done['command']==command and done['cwd']==str(ROOT),'NATIVE_TRACE')
    processes=done['processes'];need(1<=len(processes)<=2 and done['events'].get('3')==done['events'].get('5')==len(processes) and all(p['exit_code']==0 for p in processes),'NATIVE_EVENTS')
    need(processes[0]['argv']==command and processes[0]['image_sha256']==FILEBANK_SHA and processes[0]['cwd']==str(ROOT),'FILEBANK_IDENTITY')
    for p in processes[1:]:need(p['parent_key']==processes[0]['key'] and p['image_sha256']==CONHOST_SHA,'NATIVE_CHILD')
    manifest_bytes=(ROOT/'manifest.json').read_bytes();manifest=json.loads(manifest_bytes)
    expected_inputs={str(BASELINE):BASELINE_SHA,str(CANDIDATE):CANDIDATE_SHA,str(CONTROL):CONTROL_SHA,**{m['compiled']['path']:m['compiled']['sha256'] for m in candidate['models']}}
    backup_domain(manifest['inputs'],expected_inputs,ROOT/'backup')
    need(not (ROOT/'backup').is_symlink() and not (ROOT/'backup').is_junction(),'BACKUP_REPARSE')
    for r in manifest['inputs']:
        p,q=Path(r['path']),Path(r['backup']);need(not q.is_symlink() and not p.samefile(q),'BACKUP_NOT_COPY')
        need(sha(p)==r['sha256']==sha(q) and p.stat().st_size==q.stat().st_size==r['bytes'],'SOURCE_BACKUP_CHANGED')
    need(Path(manifest['stage'])==ROOT/'stage/baltic_stream_pilot','STAGE_ROOT')
    stage=Path(manifest['stage']);need({p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file()}==set(checked['payloads']),'STAGE_CENSUS')
    for n,v in checked['payloads'].items():need(sha(stage/n)==v['sha256'] and (stage/n).stat().st_size==v['bytes'],'STAGE_CHANGED')
    need({p.name for p in (ROOT/'output').iterdir()}=={'baltic_stream_pilot.pbo'},'EXTRA_OUTPUT')
    report_value={'status':'CORRECTED_BED_PBO_VERIFIED','source':{'path':str(BASELINE),'bytes':len(source),'sha256':digest(source)},'artifact':{'path':str(output),'bytes':len(result),'sha256':digest(result)},'candidate_consumer_sha256':CANDIDATE_SHA,'native_receipt':pin(ROOT/'native-process/completion.json'),
      'backup_manifest':{'path':str(ROOT/'manifest.json'),'bytes':len(manifest_bytes),'sha256':digest(manifest_bytes)},'backups_verified':len(manifest['inputs']),**checked,
      'limits':['Isolated package only; no deployment, new WRP, regenerated navmesh or native/visual acceptance.','Original config, prefix and 194 complementary entries preserved byte for byte.',
                'Process-to-artifact provenance relies on exact command and fresh output directory; observer did not capture the artifact hash at process exit. Content identity is independently verified.']}
    dump(report,report_value);print(json.dumps({k:v for k,v in report_value.items() if k not in ('payloads','native_receipt','source','limits')}))
if __name__=='__main__':main(sys.argv[1])
