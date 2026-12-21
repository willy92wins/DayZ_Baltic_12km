from materials import *
import struct,io,sys,hashlib
import numpy as np
sys.path.insert(0,os.environ.get('ODOL_READER_DIR',''))
from odol_reader import ODOL
def readbank(b):
    h=io.BytesIO(b);sizes={};props={}
    def string():
        s=bytearray()
        while True:
            c=h.read(1);assert c
            if c==b'\0':return s.decode()
            s.extend(c)
    while True:
        n=string();m=struct.unpack('<5I',h.read(20))
        if not n and m[0]==0x56657273:
            while True:
                k=string()
                if not k:break
                props[k]=string()
            continue
        if not n:break
        assert m[0]==0 and n not in sizes;sizes[n]=m[-1]
    bank={n:h.read(size) for n,size in sizes.items()}
    return props,bank
def verify():
    pbo=R/('@'+NAME)/'Addons'/(NAME+'.pbo');bb=pbo.read_bytes();props,b=readbank(bb)
    assert props['prefix']==NAME and b['config.bin'][:4]==b'\0raP'
    od=ODOL.from_bytes(b[NAME+'.p3d'],strict=True);assert od.version==56 and not od.lod_errors
    def xyz(q):return [q.x,q.y,q.z]
    center=np.array(xyz(od.model_info.bounding_center))
    levels={};stats=[]
    for l in od.lods:
        p=np.array([xyz(q) for q in l.vertices])+center
        tris=np.array([[f.vertex_indices[0],f.vertex_indices[i],f.vertex_indices[i+1]] for f in l.faces for i in range(1,len(f.vertex_indices)-1)])
        key=min([1,2,3,10000,1e13,3e15,6e15,7e15],key=lambda q:abs(q-l.resolution))
        levels[key]=(l,p,p[tris]);stats.append(dict(resolution=key,triangles=len(tris),vertices=len(p),sections=len(l.sections),components=len(l.named_selections)))
    assert set(levels)>=set([1,2,3,1e13,6e15,7e15])
    gp=dict(levels[1e13][0].named_properties);assert all(gp.get(k)==v for k,v in {'class':'house','map':'hide','autocenter':'0'}.items())
    assert 3e15 not in levels
    survey=json.loads((R/'Scripts/Solar.json').read_text('utf-8-sig'))
    entrances=survey['soleras']
    bounds=levels[1][1]
    assert np.abs(bounds[:,0]).max()<=3.9 and np.abs(bounds[:,2]).max()<=1.9 and bounds[:,1].max()<1.55
    distances={}
    for k in (1,2,3,1e13,6e15,7e15):
        tr=levels[k][2];left=tr[:,:,0].max(axis=1);right=tr[:,:,0].min(axis=1)
        assert np.all((left<=-.65)|(right>=.65)),k
        clearance=[float(left[left<=-.65].max()),float(right[right>=.65].min())]
        distances[str(k)]=clearance
    from architecture import terrain
    highest=max(float(h-terrain(x,z)) for x,h,z in bounds if h>1.45)
    assert highest<1.55,highest
    feet=[]
    gpverts=levels[1e13][1]
    soles=gpverts[gpverts[:,1]<0]
    assert len(np.unique(soles.round(5),axis=0))==32
    for x,h,z in soles:
        delta=abs(h-terrain(x,z));assert delta<.0002,(x,h,z,delta)
        feet.append([round(x,4),round(h,5),round(z,4),round(delta,7)])
    assert all(v['vertices']<32768 for v in stats)
    names=levels[1][0].textures
    for s in names:
        if s.lower().startswith('dz'):assert (DZ/s).is_file()
        elif s:assert s.lower().split(chr(92),1)[1] in b
    check=R/'Cache/check_config.bin';check.write_bytes(b['config.bin']);text=R/'Cache/check_config.cpp'
    run([BIN/'CfgConvert/CfgConvert.exe','-txt','-dst',text,check])
    cfg=text.read_text(encoding='utf-8-sig');assert 'Land_BLT_Once_AL01' in cfg and NAME+'.p3d' in cfg
    p=levels[1][1]
    report=dict(PBO_SHA256=hashlib.sha256(bb).hexdigest(),ODOL=56,bounding_center=center.tolist(),bounds=[p.min(axis=0).tolist(),p.max(axis=0).tolist()],lods=stats,properties=gp,entradas=entrances,materiales=names,camaras=[dict(uso='paso',eye=[.03,1.527,-1.88],target=[0,.59,.22]),dict(uso='detalle',eye=[-1.04,1.52351,-2.16],target=[-1.98,.99,-.10])],shadow_source_only=10000 not in levels,limites_pasillo=distances,apoyos=feet,altura_sobre_terreno_m=highest)
    from piqueras import mouth_depths
    report['piqueras_compiladas']=mouth_depths(levels[1][2])
    from topology import check as verify_topology
    report['convexos_fuente_conteo_compilado']=verify_topology(levels,b)
    (R/'qa/verificacion.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps(report,ensure_ascii=True),flush=True)
if __name__=='__main__':verify()






