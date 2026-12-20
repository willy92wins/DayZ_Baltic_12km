"""Reúne los JPG originales de la visita al Zhelcha y vincula las dos referencias históricas."""
from pathlib import Path
from datetime import datetime
import base64, json, hashlib, zipfile, io, sys
from PIL import Image
here=Path(__file__).resolve().parent
R=here.parent
K=R/'visita484'
Z=R.parent/'baltic-zhelcha-20261214/visita'
T='Baltic-Zhelcha-15'
def sha(f):
    with f.open('rb') as src: return hashlib.file_digest(src,'sha256').hexdigest()
def get(f):return json.loads(f.read_bytes())
def frames(f):return [json.loads(row) for row in (f/'frames.jsonl').read_bytes().splitlines() if row.strip()]
def write(f,b):
    if not f.exists():
        with f.open('xb') as g:g.write(b)
    if f.read_bytes()!=b:raise RuntimeError('Ya existe una entrega distinta en '+str(f))
def asdata(f):return 'data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
def original(f,d,idx):
    assert f.suffix=='.jpg' and sha(f)==d['sha']==idx['files']['images/'+d['source']]
    assert idx['run']==d['run'] and d['view']=='first' and d['aim'] and d['stable_candidate'] and d['in_window']
    assert d['feedback']['converged'] and not d['frame']['frame_stale'] and d['frame']['crop_space']=='client'
    assert d['stage'].startswith('READY;'+d['site']+';')
    with Image.open(f) as im:
        assert im.format=='JPEG' and im.size==(1600,900)
        im.verify()
    return dict(sha256=d['sha'],angle_error=d['feedback']['error_final_deg'],camera=d['site'],at=d['at'])
refs={'ZALTO':('anterior','alto','fac904f7'),'ZPUNTA':('actual','frente','6bbc48d7')}
def ref(site):
    name=site['id']
    folder,photo,version=refs[name]
    old=Z/folder
    manifest=get(old/'plan.json')
    assert manifest['graph']['package'].startswith(version)
    assert [s for s in manifest['mission']['views'] if s['id']==name]==[site]
    idx=get(old/'index.json')
    assert sha(old/'frames.jsonl')==idx['files']['frames.jsonl']
    image=old/(photo+'.jpg')
    match,=[d for d in frames(old) if d['site']==name and d['sha']==sha(image)]
    return image,version,original(image,match,idx)
def gallery():
    pref=get(K/'geo-views.json')
    assert sha(Path(pref['mini']))==pref['pin'] and sha(K/pref['script'])==pref['code']
    m=get(Path(pref['mini']))
    assert m['graph']['package']==pref['package']=='bd4d9303f08299184caa3f179bf094c3d6b19030ac222506037060825bdb1dac'
    final=Path(pref['archive'])
    assert sha(final)==pref['package']
    sites=m['mission']['views']
    assert [a['id'] for a in sites]==['ZALTO','ZCURVA','ZLAGO','ZPUNTA']
    for site in sites:
        if site['id'] in refs:print('Referencia',ref(site)[2])
    if '--referencias' in sys.argv:return
    num=pref['pin'][:12]
    receipt=get(K/'recibos'/(num+'.json'))
    assert receipt['job']==pref['pin'] and receipt['task']=='views' and receipt['clean'] and not receipt['errors']
    assert receipt['verdict']=='CLEAN_TERMINAL' and receipt['terminal']=='END;4'
    directory=K/receipt['rel']
    assert directory.name=='short-views-'+num
    assert sha(directory/'index.json')==receipt['index_sha256']
    idx=get(directory/'index.json')
    assert idx['job']==pref['pin'] and idx['run']==receipt['run'] and idx['terminal']
    for f in ('frames.jsonl','installed.json','checked.json','close.json',m['mission']['log']):
        assert sha(directory/f)==idx['files'][f]
    actual=get(directory/'installed.json')
    assert actual['addons']==m['graph']['addons'] and actual['files']==m['mission']['files']
    rows=(directory/m['mission']['log']).read_text('utf-8-sig').splitlines()
    assert rows[0]==m['mission']['header'] and rows[-1]==m['mission']['terminal']
    captions=get(here/'notas15.json')
    out=final.parent
    stills=out/T
    stills.mkdir(exist_ok=True)
    assert stills.resolve()==stills
    results=[]
    images=[]
    archive=io.BytesIO()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for i,site in enumerate(sites):
            name=site['id']
            d,=[r for r in frames(directory) if r['site']==name and r['stable_candidate'] and r['run']==receipt['run']]
            assert d['stage'] in rows and Path(d['source']).name==d['source']
            assert 'LEAVE;'+name+';' in '\n'.join(rows[rows.index(d['stage'])+1:])
            src=directory/'images'/d['source']
            result=original(src,d,idx)
            note=captions[name]
            assert note['sha']==result['sha256']
            file=f'{i+1:02d}-'+note['slug']+'.jpg'
            assert Path(file).name==file
            write(stills/file,src.read_bytes())
            assert sha(stills/file)==d['sha']
            captured=datetime.fromisoformat(d['at']).astimezone().timetuple()[:6]
            z.writestr(zipfile.ZipInfo(file,captured),src.read_bytes())
            x,y,t=site['feet']
            item=dict(src=asdata(src),file=file,title=note['title'],short=note['short'],note=note['note'],coord=f'X {x} · Z {t}')
            result.update(file=file,feet=site['feet'],target=site['target'],observation=note['note'])
            if name in refs:
                old,version,oldrow=ref(site)
                item.update(old=asdata(old),ref=version)
                result.update(previous=dict(version=version,**oldrow))
            results.append(result)
            images.append(item)
    assert len({x['sha256'] for x in results})==4
    pack=out/(T+'.zip')
    write(pack,archive.getvalue())
    with zipfile.ZipFile(pack) as z:
        assert z.namelist()==[o['file'] for o in results] and z.testzip() is None
        for o in results: assert hashlib.sha256(z.read(o['file'])).hexdigest()==o['sha256']
    html=(here/'galeria15.html').read_text('utf8')
    assert html.count('__VISTAS__')==1
    page=out/(T+'.html')
    write(page,html.replace('__VISTAS__',json.dumps(images,ensure_ascii=False).replace('</','<\\/')).encode('utf-8'))
    summary=dict(package=pref['package'],dayz=m['runtime']['version'],run=receipt['run'],job=pref['pin'],
                 receipt=receipt['verdict'],outcomes=results,zip_sha256=sha(pack),html_sha256=sha(page))
    write(R/'evidencia'/'vista15.json',json.dumps(summary,ensure_ascii=False,indent=2).encode())
    print('Entrega',pack.stat().st_size,page.stat().st_size)
if __name__=='__main__':gallery()
