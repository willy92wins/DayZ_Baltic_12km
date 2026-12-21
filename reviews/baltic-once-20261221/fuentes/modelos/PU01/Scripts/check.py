from materials import *
import struct,io,sys,hashlib
sys.path.insert(0,os.environ['PU01_ODOL'])
sys.path.insert(0,os.environ['PU01_PY3D'])
from odol_reader import ODOL
import bis_reader
production_variant=bis_reader.lzo_variant_for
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
    from paridad import reconcile
    alternatives={}
    for mode in ('BI','estandar'):
        def variant(stream,version):
            return mode=='estandar' if stream=='vertex' else production_variant(stream,version)
        bis_reader.lzo_variant_for=variant
        od=ODOL.from_bytes(b[NAME+'.p3d'],strict=True)
        assert od.version==56 and not od.lod_errors
        comparisons=reconcile(SRC/(NAME+'.p3d'),od)
        alternatives[mode]=comparisons
        print(mode,comparisons,flush=True)
        if all(v['solo_fuente']==v['solo_compilado']==0 for v in comparisons.values()):break
    else:raise ValueError(alternatives)
    def xyz(q):return [q.x,q.y,q.z]
    center=np.array(xyz(od.model_info.bounding_center))
    levels={};stats=[]
    for l in od.lods:
        p=np.array([xyz(q) for q in l.vertices])+center
        tris=np.array([[f.vertex_indices[0],f.vertex_indices[i],f.vertex_indices[i+1]] for f in l.faces for i in range(1,len(f.vertex_indices)-1)])
        key=min([1,2,3,10000,1e13,3e15,6e15,7e15],key=lambda q:abs(q-l.resolution))
        levels[key]=(l,p,p[tris]);stats.append(dict(resolution=key,triangles=len(tris),vertices=len(p),sections=len(l.sections),components=len(l.named_selections)))
    assert set(levels)>=set([1,2,3,1e13,3e15,6e15,7e15])
    gp=dict(levels[1e13][0].named_properties);assert all(gp.get(k)==v for k,v in {'class':'house','map':'house','autocenter':'0'}.items())
    def hit(key,orig,direct,axis):
        tr=levels[key][2];a,b,c=tr[:,0],tr[:,1],tr[:,2];u,v=[k for k in (0,1,2) if k!=axis]
        e1=b-a;e2=c-a
        det=e1[:,u]*e2[:,v]-e1[:,v]*e2[:,u]
        dx=orig[u]-a[:,u];dy=orig[v]-a[:,v]
        with np.errstate(divide='ignore',invalid='ignore'):
            i=(dx*e2[:,v]-dy*e2[:,u])/det;j=(dy*e1[:,u]-dx*e1[:,v])/det
            t=(a[:,axis]+e1[:,axis]*i+e2[:,axis]*j-orig[axis])*direct
        with np.errstate(invalid='ignore'):mask=(abs(det)>1e-10)&(i>=-.00001)&(j>=-.00001)&(i+j<=1.00001)&(t>=-.00001)
        return float(t[mask].min()) if mask.any() else 1e4
    entrances=[]
    for label,x,z,h,w,wall,sign in [('plaza',0,-6,-.1529603,2.45,-4,1),('servicio',6,6,-.2658006,2.2,4.45,-1)]:
        k=3e15;road=1-hit(k,(x,1,z+.0002*sign),-1,1);assert abs(road-h)<.004,(road,h)
        for key in (1e13,6e15,7e15):
            for xx in np.linspace(x-w/2+.011,x+w/2-.011,11):
                for yy in (.35,1.0,1.8,2.35):assert hit(key,(xx,yy,z-.08*sign),sign,2)>abs(wall-z)+.30,(label,key,xx,yy)
            for xx in (x-w/2-.09,x+w/2+.09):assert hit(key,(xx,1.1,z-.08*sign),sign,2)<abs(wall-z)+.28
        entrances.append(dict(name=label,x=x,y=round(road,6),z=z,width=w))
    for k in (1e13,):
        for delta in np.linspace(-.50,.50,11):
            for x,z,d,axis,length in [(delta,-5.95,1,2,7.99),(0,2.28+delta,1,0,6),(6+delta,2.28,1,2,3.7)]:
                for h in (.25,1.55,1.8):assert hit(k,(x,h,z),d,axis)>length,(x,h,z,d,axis)
    for delta in np.linspace(-.50,.50,11):
        samples=[(delta,z) for z in np.linspace(-5.99,2.28,151)]+[(x,2.28+delta) for x in np.linspace(0,6,126)]+[(6+delta,z) for z in np.linspace(2.28,5.99,151)]
        for x,z in samples:
            y=1-hit(3e15,(x,1,z),-1,1)
            assert -.28<y<.02,(x,z,y)
    for x,z in [(0,-2.61),(-10.12,3.43)]:
        assert abs(2-hit(3e15,(x,2,z),-1,1))<.035
        assert all(hit(1e13,(x,1.55,z),d,a)>.18 for d in (-1,1) for a in (0,2))
    for x in (-10.9,-10.25,-9.3):
        for z in np.linspace(-3.45,3.27,51):
            expected=(3.27-z)*3.6/6.72
            actual=5-hit(3e15,(x,5,z),-1,1)
            assert abs(actual-expected)<.025,(x,z,actual,expected)
    assert max(a['vertices'] for a in stats)<32768,stats
    names=levels[1][0].textures
    for s in names:
        if s.lower().startswith('dz'):assert (DZ/s).is_file()
        elif s:assert s.lower().split(chr(92),1)[1] in b
    check=R/'Cache/check_config.bin';check.write_bytes(b['config.bin']);text=R/'Cache/check_config.cpp'
    run([BIN/'CfgConvert/CfgConvert.exe','-txt','-dst',text,check])
    cfg=text.read_text(encoding='utf-8-sig');assert 'Land_BLT_Once_PU01' in cfg and NAME+'.p3d' in cfg
    p=levels[1][1]
    report=dict(paridad=alternatives,decodificacion_vertices=mode,PBO_SHA256=hashlib.sha256(bb).hexdigest(),ODOL=56,bounding_center=center.tolist(),bounds=[p.min(axis=0).tolist(),p.max(axis=0).tolist()],lods=stats,properties=gp,entradas=entrances,materiales=names,camaras=[dict(uso='paso',eye=[0,1.55,-2.61],target=[0,1.42,2.28]),dict(uso='escalera',eye=[-10.12,1.55,3.43],target=[-10.05,3.79,-4.23])],shadow_source_only=10000 not in levels)
    from topology import check as verify_topology
    report['convexos_fuente_conteo_compilado']=verify_topology(levels,b)
    (R/'qa/verificacion.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps(report,ensure_ascii=True),flush=True)
if __name__=='__main__':verify()







