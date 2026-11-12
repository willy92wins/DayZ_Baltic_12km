"""Independent binding and finite native contact checks; no traversal inference."""
from pathlib import Path
import sys,math,shutil
WORK=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(WORK/'tools/cap_surface_correction'))
from core import *
import native
UNIT=BASE/'q11-native-slopes-20261112'
OUT=UNIT/'native-r2'
REVIEW=WORK/'reviews/baltic-q11-native-slopes-20261112'

def finite(x):return type(x) in (int,float) and math.isfinite(x)

def contacts(c,d):
    native.judge(c,d)
    specs=c['probes'];rows=d['m_Probes']
    need(len(specs)==112 and len(rows)==224,'PROBE_CENSUS')
    need(len({(p['id'],p['face']) for p in specs})==16,'FACE_CENSUS')
    first={};summary=[];last=d['m_Objects'][-1]['m_Time']
    for i,row in enumerate(rows):
        spec=specs[i%112]
        need(row['m_Index']==i%112 and row['m_Pass']==i//112,'PROBE_ORDER')
        need(type(row['m_Time']) is int and last<=row['m_Time']<=d['m_Finished'],'PROBE_TIME');last=row['m_Time']
        need(native.close([row['m_X'],row['m_Z']],[spec['point'][0],spec['point'][2]],.001),'PROBE_XZ')
        need(finite(row['m_TerrainY']) and abs(row['m_TerrainY']-spec['point'][1])<10,'TERRAIN_VALUE')
        need(spec['point'][1]-row['m_TerrainY']<=-.001,'BED_NOT_BELOW_NATIVE_TERRAIN')
        need(row['m_Shape']=='' and type(row['m_NativeID']) is int and row['m_NativeID']==0,'OBJECT_CONTACT')
        # Enforce JsonSerializer emits bool as integer 0/1 (observed native wire).
        need(all(type(row[k]) in (bool,int) and row[k]==1 for k in ('m_GroundHit','m_GeomHit')),'NO_CONTACT')
        need(native.close([row['m_Ground'][0],row['m_Ground'][2]],[spec['point'][0],spec['point'][2]],.001),'GROUND_XZ')
        need(native.close([row['m_Geom'][0],row['m_Geom'][2]],[spec['point'][0],spec['point'][2]],.001),'GEOM_XZ')
        need(all(finite(x) for x in row['m_Ground']+row['m_Geom']+row['m_Normal']),'NONFINITE_CONTACT')
        need(abs(row['m_Ground'][1]-row['m_TerrainY'])<=.001 and abs(row['m_Geom'][1]-row['m_TerrainY'])<=.001,'CONTACT_TERRAIN_RESIDUAL')
        if i<112:
            first[i]=row
            summary.append({'index':i,'id':spec['id'],'face':spec['face'],'point':spec['point'],
                            'terrain_y':row['m_TerrainY'],'ground_y':row['m_Ground'][1],
                            'contact_y':row['m_Geom'][1],'shape':row['m_Shape'],'native_id':row['m_NativeID'],
                            'normal':row['m_Normal'],'bed_minus_native_terrain_m':spec['point'][1]-row['m_TerrainY']})
        else:
            old=first[i%112]
            need(row['m_Time']>=rows[111]['m_Time']+5000,'CONTACT_SETTLEMENT')
            need(row['m_Shape']==old['m_Shape'] and row['m_NativeID']==old['m_NativeID'],'CONTACT_ID_STABILITY')
            for key in ('m_Ground','m_Geom','m_Normal'):need(native.close(row[key],old[key],.001),'CONTACT_STABILITY')
            need(abs(row['m_TerrainY']-old['m_TerrainY'])<=.001,'TERRAIN_STABILITY')
    return {'status':'FINITE_NATIVE_CONTACTS_OBSERVED','points':112,'passes':2,'faces':16,
            'max_ground_vs_surface_y_m':max(abs(r['ground_y']-r['terrain_y']) for r in summary),
            'max_contact_vs_surface_y_m':max(abs(r['contact_y']-r['terrain_y']) for r in summary),
            'max_bed_minus_native_terrain_m':max(r['bed_minus_native_terrain_m'] for r in summary),
            'object_contacts':sum(bool(r['shape']) for r in summary),'rows':summary,
            'traversal_acceptance':False,'continuous_native_burial':False}

def main():
    dep=read(OUT/'deployment.json');c=read(native.check(dep['contract']))
    runtime=read(REVIEW/'runtime-r2.json')
    need(runtime['launch']['status']=='succeeded' and runtime['close']['run_retired'] is True and runtime['release']['released'] is True,'LIFECYCLE')
    need(runtime['launch']['run_id']==runtime['close']['run_id'],'RUN_BINDING')
    need(runtime['args']['mission']==c['mission'] and runtime['args']['mode']=='server' and runtime['args']['extra_mods']==[native.MOD.name] and runtime['args']['no_file_patching'] is True and runtime['args']['no_base_mods'] is True,'ARGS')
    for r in dep['deployed']+c['inputs']+c['packages']+c['runtime']:native.check(r)
    need({str(p) for p in native.MOD.rglob('*') if p.is_file()}=={r['path'] for r in dep['deployed'] if r['path'].endswith('.pbo')},'MOD_SCOPE')
    objects,_=native.expected();need(objects==c['objects'],'SOURCE_REBIND')
    rpt=[];logs=[]
    for p in native.PROFILE.glob('*.RPT'):
        if p.stat().st_mtime<runtime['launch_started_epoch']:continue
        with p.open('r',encoding='utf-8',errors='replace') as f:head=f.read(16384).lower()
        if c['mission'].lower() in head:rpt.append(p)
    for p in native.PROFILE.glob('script*.log'):
        if p.stat().st_mtime>=runtime['launch_started_epoch'] and p.stat().st_size<16*1024**2 and c['nonce'] in p.read_text(encoding='utf-8',errors='replace'):logs.append(p)
    need(len(rpt)==len(logs)==1,'EVIDENCE_UNIQUE')
    dest=OUT/'runtime';dest.mkdir();copies=[]
    for src,name,limit in [(rpt[0],'server.RPT',64*1024**2),(logs[0],'server-script.log',16*1024**2),(native.PROFILE/('baltic-q11-'+c['nonce']+'.json'),'capture.json',8*1024**2),(native.PROFILE/('baltic-q11-'+c['nonce']+'-placement.json'),'placement.json',8*1024**2),(REVIEW/'runtime-r2.json','runtime-tools.json',1024**2)]:
        need(src.stat().st_size<=limit and src.stat().st_mtime>=runtime['launch_started_epoch'],'EVIDENCE_BOUNDS')
        with src.open('rb') as f,(dest/name).open('xb') as g:shutil.copyfileobj(f,g)
        need(sha(src)==sha(dest/name),'COPY');copies.append({'source':pin(src),'copy':pin(dest/name)})
    text=(dest/'server.RPT').read_text(encoding='utf-8',errors='replace')
    cmds=[l for l in text.splitlines() if l.startswith('==') and '-mod=' in l.lower()]
    need(len(cmds)==1 and 'Termination successfully' in text,'RPT');native.command_scope(cmds[0])
    log=(dest/'server-script.log').read_text(encoding='utf-8',errors='replace')
    need('Virtual Machine Exception' not in log and 'BALTIC_Q11_DONE '+c['nonce']+' CAPTURED' in log,'SCRIPT_RESULT')
    placement=native.judge(c,read(dest/'placement.json'));probes=contacts(c,read(dest/'capture.json'))
    dump(dest/'receipt.json',{'run_id':runtime['launch']['run_id'],'deployment':pin(OUT/'deployment.json'),'copies':copies})
    dump(dest/'consumed.json',{'placement':placement,'contacts':probes,'receipt':pin(dest/'receipt.json')})
    print(json.dumps({'placement':placement,'contacts':{k:v for k,v in probes.items() if k!='rows'}}),flush=True)

if __name__=='__main__':main()
