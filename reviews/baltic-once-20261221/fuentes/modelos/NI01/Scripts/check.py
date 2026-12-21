from materials import *
import struct,io,sys,hashlib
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
    for label,x,z,h,w,wall,sign in [('plaza',2.4,-5.5,-.0965302,2.45,-4.90,1),('servicio',-3,5.5,-.0736801,2.3,4.90,-1)]:
        k=3e15;road=1-hit(k,(x,1,z+.0002*sign),-1,1);assert abs(road-h)<.004,(road,h)
        for key in (1e13,6e15,7e15):
            for xx in np.linspace(x-w/2+.011,x+w/2-.011,11):
                for yy in (.35,1.0,1.8,2.35):assert hit(key,(xx,yy,z-.08*sign),sign,2)>abs(wall-z)+.30,(label,key,xx,yy)
            for xx in (x-w/2-.09,x+w/2+.09):assert hit(key,(xx,1.1,z-.08*sign),sign,2)<abs(wall-z)+.28
        entrances.append(dict(name=label,x=x,y=round(road,6),z=z,width=w))
    for k in (1e13,):
        for delta in np.linspace(-.50,.50,11):
            for x,z,d,axis,length in [(2.4+delta,-5.49,1,2,5.49),(2.4,delta,-1,0,5.4),(-3+delta,0,1,2,5.49)]:
                for h in (.25,1.55,1.8):assert hit(k,(x,h,z),d,axis)>length,(x,h,z,d,axis)
    for delta in np.linspace(-.50,.50,11):
        samples=[(2.4+delta,z) for z in np.linspace(-5.49,0,151)]+[(x,delta) for x in np.linspace(-3,2.4,181)]+[(-3+delta,z) for z in np.linspace(0,5.49,151)]
        for x,z in samples:
            y=1-hit(3e15,(x,1,z),-1,1)
            assert -.30<y<.02,(x,z,y)
    from pathlib import Path
    survey=json.loads((R/'Scripts/Cotas.json').read_text(encoding='utf-8-sig'))
    errors=[]
    for x,h,z in survey['vertices']:
        centre=2.4 if z<0 else -3
        sample_x=x+float(np.sign(centre-x))*.001
        got=1-hit(3e15,(sample_x,1,z),-1,1)
        errors.append(abs(got-h))
    assert max(errors)<.0001,max(errors)
    for x,z in [(3.3,-4.05),(-2.8,2.8)]:
        assert abs(2-hit(3e15,(x,2,z),-1,1))<.035
        assert all(hit(1e13,(x,1.55,z),d,a)>.18 for d in (-1,1) for a in (0,2))
    names=levels[1][0].textures
    for s in names:
        if s.lower().startswith('dz'):assert (DZ/s).is_file()
        elif s:assert s.lower().split(chr(92),1)[1] in b
    check=R/'Cache/check_config.bin';check.write_bytes(b['config.bin']);text=R/'Cache/check_config.cpp'
    run([BIN/'CfgConvert/CfgConvert.exe','-txt','-dst',text,check])
    cfg=text.read_text(encoding='utf-8-sig');assert 'Land_BLT_Once_NI01' in cfg and NAME+'.p3d' in cfg
    p=levels[1][1]
    report=dict(PBO_SHA256=hashlib.sha256(bb).hexdigest(),ODOL=56,bounding_center=center.tolist(),bounds=[p.min(axis=0).tolist(),p.max(axis=0).tolist()],lods=stats,properties=gp,entradas=entrances,materiales=names,camaras=[dict(uso='paso',eye=[3.3,1.55,-4.05],target=[-2.2,2.05,2.1]),dict(uso='secadero',eye=[-2.8,1.55,2.8],target=[4.9,1.72,1.3])],shadow_source_only=10000 not in levels)
    from architecture import parts
    def bounds(p):
        pts=np.array(p['v']); return np.array([pts.min(axis=0),pts.max(axis=0)])
    brick=[bounds(o) for o in parts if o['n']=='Lateral de hornada']
    records=[]
    lodpts=levels[1][1]
    plates=[o for o in parts if o['n']=='Anclaje de la ménsula']
    seats=[o for o in parts if o['n']=='Asiento del vuelo']
    assert len(plates)==len(seats)==3
    for plate,seat in zip(plates,seats):
        bb=bounds(plate); tt=bounds(seat)
        spans=[w for w in brick if w[0,2]<bb[0,2]<bb[1,2]<w[1,2] and w[0,0]<bb[1,0] and w[1,0]>bb[0,0]]
        assert all(any(w[0,0]-.001<=x<=w[1,0]+.001 for w in spans) for x in np.linspace(bb[0,0],bb[1,0],201))
        support=spans[0]
        overlap=bb[1,1]-support[0,1]
        assert overlap>.01
        for o in (plate,seat):
            for x,y,z in o['v']:
                assert np.min(np.linalg.norm(lodpts-[x,z,y],axis=1))<.0001
        roof_lower=2.50+(tt[1,1]+5.18)*1.05/4.44
        assert roof_lower < tt[1,2] < roof_lower+.10
        records.append(dict(x=float(bb[:,0].mean()),solape_placa_m=round(float(overlap),5),entrega_asiento_m=round(float(tt[1,2]-roof_lower),5)))
    report['apoyos_marquesina']=records

    report['error_maximo_guias_64_m']=max(errors)
    from topology import check as verify_topology
    report['convexos_fuente_conteo_compilado']=verify_topology(levels,b)
    (R/'qa/verificacion.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps(report,ensure_ascii=True),flush=True)
if __name__=='__main__':verify()






