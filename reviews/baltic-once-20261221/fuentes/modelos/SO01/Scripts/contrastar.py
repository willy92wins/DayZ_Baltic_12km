"""Verify the visual revision against the previous SO01 ZIP passed on the command line."""
from pathlib import Path
import struct,hashlib,io,sys,json,zipfile
from check import readbank,R,SRC,NAME,ODOL
from odol_reader import LOD
import py3d_frozen as py3d

def digest(data):
    return hashlib.sha256(data).hexdigest()

def special_mlod(data):
    signatures={}
    for lod in py3d.P3D(io.BytesIO(data)).lods:
        if lod.resolution<10000:continue
        output=io.BytesIO()
        lod.write(output)
        signatures[str(lod.resolution)]=digest(output.getvalue())
    return signatures

def special_odol(data):
    starts=[]
    original=LOD.read
    def record(reader,resolution):
        starts.append(reader.position)
        return original(reader,resolution)
    LOD.read=staticmethod(record)
    try: model=ODOL.from_bytes(data,strict=True)
    finally: LOD.read=staticmethod(original)
    assert not model.lod_errors and len(starts)==len(model.lods)
    return {str(l.resolution):digest(data[a:l.declared_end]) for a,l in zip(starts,model.lods) if l.resolution>=10000}

def check(previous):
    with zipfile.ZipFile(previous) as old:
        pbo_name='@'+NAME+'/Addons/'+NAME+'.pbo'
        mlod_path='Fuente/'+NAME+'/'+NAME+'.p3d'
        a=readbank(old.read(pbo_name))[1];b=readbank((R/pbo_name).read_bytes())[1]
        assert a['config.bin']==b['config.bin']
        ma,mb=special_mlod(old.read(mlod_path)),special_mlod((R/mlod_path).read_bytes())
        oa,ob=special_odol(a[NAME+'.p3d']),special_odol(b[NAME+'.p3d'])
        assert ma==mb and len(ma)==5,(ma,mb)
        assert oa==ob and len(oa)==4,(oa,ob)
        assert old.read('Referencias/SO01.png')==(R/'Referencias/SO01.png').read_bytes()
        assert old.read('Scripts/Cotas.json')==(R/'Scripts/Cotas.json').read_bytes()
        assert {k for k in b if k.endswith('.paa')}=={'data'+chr(92)+n+'_co.paa' for n in ('cast','linen','sign','split')}
        from architecture import parts
        import numpy as np
        for p in (p for p in parts if p['n']=='Toalla de lino'):
            from collections import Counter
            edges=Counter((a,b) for face in p['f'] for a,b in zip(face,face[1:]+face[:1]))
            assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
            size=np.ptp(np.array(p['v']),axis=0)
            assert size[0]>.46 and size[1]>.10 and size[2]>.44
        qa=R/'qa/verificacion.json'
        report=json.loads(qa.read_text(encoding='utf8'))
        report['comparacion_entrega_original']={'SHA256_zip_original':digest(Path(previous).read_bytes()),'MLOD_especiales_iguales':ma,'ODOL_especiales_identicos_en_bytes':oa,'toallas_cerradas':sum(p['n']=='Toalla de lino' for p in parts),'misma_referencia_cotas_config':True}
        qa.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
        print('IDENTICO',len(ma),len(oa),report['comparacion_entrega_original']['toallas_cerradas'])
if __name__=='__main__':check(sys.argv[1])

