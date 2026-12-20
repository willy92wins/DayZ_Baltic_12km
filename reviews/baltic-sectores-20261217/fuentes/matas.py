from contacto_litoral import *
from road_texture_inputs.consume import dds
from dibuja_costera import tierra
import base64
micros=D/'micros'
sys.path.insert(0,str(micros))
import lzokay
NREF=D/'N1';K0=D/'piel9';M0=D/'optima3'
def leer_bosque():
 x=read(NREF/'copas.json')
 d=np.frombuffer(base64.b64decode(x['plantas']),'u1').reshape(-1,3)
 off=np.frombuffer(base64.b64decode(x['rejilla']),'<u4')
 u=np.repeat(np.arange(192*192),np.diff(off))
 # Centros de los intervalos de 25 cm del atlas. Los pies exactos se comprueban independientemente en el WRP.
 q=np.column_stack([u%192,u//192])*64.+(d[:,:2]+.5)/4.
 return q,d[:,2]//32
def rastrear():
 r=read(NREF/'wrp.json')
 raw=(NREF/'baltic_trial.wrp').read_bytes()
 assert code(raw)==r['wrp']=='b35c2794671e0142a736d90350eacd14d9f4f5b580d548ab02bdd924ebecb78a'
 o=np.frombuffer(raw,dtype=vv.DTYPE,count=r['objetos'],offset=r['offset'])
 cat=read(E/'especies.json')
 centers=np.zeros((r['catalogo'],3))
 for i,v in cat.items():centers[int(i)]=v['centro']
 idx=np.flatnonzero(np.isin(o['model'],np.array(list(map(int,cat)))))
 m=o['matrix'][idx].astype(float);mod=o['model'][idx]
 x=m[:,9:]-np.einsum('ij,ijk->ik',centers[mod],m[:,:9].reshape(-1,3,3))
 return x,mod,cat,o['ids'][idx]
def elem(i,j,what='m'):return f'dayz_baltic_12km_dev/tb/narva_trial/data/layers/{what}_{i:03}_{j:03}_'+('lca.paa'if what=='m'else 'lco.paa')
def principal0(b):
 ofs=struct.unpack_from('<I',b,b.index(b'GGATSFFO')+12)[0]
 wh=struct.unpack_from('<HH',b,ofs)
 size=int.from_bytes(b[ofs+4:ofs+7],'little');d=b[ofs+7:ofs+7+size]
 assert wh in [(512,512),(32768+512,512)]and int.from_bytes(b[:2],'little')==0xff05
 if wh[0]>512:d=lzokay.decompress(d,512*512)
 return np.array(dds(d,512,512,0xff05))[:,:,:3]
def leer_m0():
 p=K0/'m0.dxt';b=p.read_bytes()
 assert code(b)==read(K0/'areas.json')['sha'][p.name]
 return np.frombuffer(b,dtype='B').reshape(3072,3072,16)
def leer_lca(block,i,j):
 return np.array(dds(block[j*96:j*96+96,i*96:i*96+96].tobytes(),384,384,0xff05))[:,:,:3]
test={'V30':[[977,487],[580,342]],'V31':[[1132,610],[1318,385]],'V32':[[616,516],[740,491],[305,395]],'V33':[[810,660],[252,511],[825,426]],'V34':[[430,375],[679,415]]}
def plantas():
 t=np.load(NREF/'altura_prueba.npy');ab=read(D/'rutaN1.json')
 assert set(test)=={q['id']for q in ab}
 pie,tipo,cat,ids=rastrear();tree=cKDTree(pie[:,::2]);files=leer_m0()
 out={}
 print(read(E/'capas_inicial.json')['paletas'][:2],flush=True)
 with zipfile.ZipFile(io.BytesIO((M0/'piel.zip').read_bytes()))as z:
  tabla=read(M0/'piezas.json')
  for v in ab:
   pos=np.array(v['feet']);dest=np.array(v['target']);eye=pos+[0.,1.698,0.];d=dest-eye;d/=np.linalg.norm(d)
   u=np.cross([0,1,0],d);u/=np.linalg.norm(u);mat=np.stack([u,np.cross(d,u),d])
   datos=[]
   for px,py in test[v['id']]:
    ray=np.array([(px-800)/801,(450-py)/801,1.])@mat
    q=eye+(.75-eye[1])/ray[1]*ray
    h=float(tierra(t,q[None,::2])[0])
    dis,kk=tree.query(q[::2],k=5)
    x,y=int(q[0]),12287-int(q[2]);i=x//384;j=y//384
    m=leer_lca(files,i,j)
    tex=elem(i,j)
    if tex in tabla:
     pack=z.read(tex);assert code(pack)==tabla[tex]['resultado']and np.array_equal(principal0(pack)[64:-64,64:-64],m)
    ny,nx=y%384,x%384
    d0=m[max(ny-1,0):ny+2,max(nx-1,0):nx+2]
    lista=[dict(xz=pie[g,::2],dist=round(float(r),3),y=pie[g,1],id=ids[g],tipo=Path(cat[str(tipo[g])]['modelo']).stem)for g,r in zip(kk,dis)]
    r=dict(pixel=[px,py],xz=q[::2],terreno=h,mascara=m[ny,nx],alrededor=np.mean(d0,(0,1)),proximo=lista[0],objetos=lista)
    print(v['id'],px,py,q[::2].round(1),round(h,2),r['mascara'],r['alrededor'].round(),lista[0]['dist'],lista[0]['tipo'],flush=True)
    datos.append(r)
   out[v['id']]=datos
 save(E/'bajos-N.json',out)
if __name__=='__main__':plantas()
