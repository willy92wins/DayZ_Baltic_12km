from pathlib import Path
import importlib.util,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *

def main():
    candidate,control=inputs();reader=ROOT/'source-r0/pbo_origin.py';need(sha(reader)==READER_SHA,'READER_PIN')
    spec=importlib.util.spec_from_file_location('origin_pbo',reader);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    raw,properties,entries=module.read_pbo(BASELINE);need(digest(raw)==BASELINE_SHA and len(entries)==202 and properties=={'prefix':'baltic_stream_pilot','product':'dayz ugc'},'BASELINE_CONTRACT')
    backup=ROOT/'backup';backup.mkdir(exist_ok=False);input_rows=[]
    for p in [BASELINE,CANDIDATE,CONTROL,*[Path(m['compiled']['path']) for m in candidate['models']]]:
        q=backup/p.name;need(not q.exists(),'BACKUP_COLLISION')
        # Consumer receipts share names; keep their role in the backup filename.
        if p==CANDIDATE:q=backup/'candidate-consumed.json'
        elif p==CONTROL:q=backup/'control-consumed.json'
        with q.open('xb') as f:f.write(p.read_bytes())
        need(sha(p)==sha(q),'BACKUP_CHECK');input_rows.append({**pin(p),'backup':str(q)})
    stage=ROOT/'stage/baltic_stream_pilot';stage.mkdir(parents=True,exist_ok=False);expected={};replacements={};byid={m['id']:m for m in control['models']}
    for m in candidate['models']:
        name=Path(m['name']).name;old=byid[m['id']]
        need(m['name']==old['name'] and name not in replacements and entries[name]==Path(old['compiled']['path']).read_bytes(),'BASELINE_CONTROL')
        data=Path(m['compiled']['path']).read_bytes();need(digest(data)==m['compiled']['sha256'] and data!=entries[name],'REPLACEMENT')
        replacements[name]=data
    need(len(replacements)==8,'TARGET_COUNT')
    for name,old in entries.items():
        data=replacements.get(name,old);p=stage/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(data)
        need(p.read_bytes()==data,'STAGE_CHECK');expected[name]={'bytes':len(data),'sha256':digest(data)}
    dump(ROOT/'manifest.json',{'status':'BED_PACKAGE_PREPARED','inputs':input_rows,'properties':properties,'entries':expected,'changed':sorted(replacements),'stage':str(stage)})
    print(json.dumps({'status':'BED_PACKAGE_PREPARED','entries':len(entries),'changed':len(replacements),'backups':len(input_rows)}))
if __name__=='__main__':main()
