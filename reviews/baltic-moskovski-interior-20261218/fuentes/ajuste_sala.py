"""Medida independiente sobre las caras del ODOL cargado. No importa ni reconstruye el modelo de autor."""
from paso import *
def medir(d):
 path=T/d/'native/output/baltic_moskovski_m01.p3d'
 assert sha(path)==read(T/d/'odol.json')['odol']
 obj=od.ODOL.from_bytes(path.read_bytes(),strict=True);lod=nearlod(obj,1)
 p=localp(lod);v=np.array(lod.uv_sets[0].uv_data).reshape(-1,2)
 plantas=defaultdict(list)
 for sec in lod.sections:
  mat=Path(lod.materials[sec.material_index].material_name).stem
  for i in sec.get_face_indices(lod.faces):
   ids=list(lod.faces[i].vertex_indices)
   for j in range(1,len(ids)-1):plantas[mat].append([ids[0],ids[j],ids[j+1]])
 def indices(k):return np.unique(plantas[k])
 u=np.array([1.,-1.,0.])/math.sqrt(2);h=np.array([1.,1.,0.])/math.sqrt(2)
 q=(p-[3.941,2.531,0.])@np.stack([u,h,[0,0,1.]]).T
 def menor(a,x,b):return (x>=a)&(x<=b)
 red=q[indices('calado')]
 red=red[(red[:,0]>.56)&(red[:,0]<1.04)&(np.abs(red[:,1])<.042)]
 assert len(red)>4 and red[:,2].min()<1.166<2.66<red[:,2].max()
 assert np.ptp(red[:,1])<1e-4
 of=indices('oficio');a,b=v[of].T*2048.
 top=q[of[(menor(1509,a,1753)&menor(1427,b,1743)&menor(1.17,q[of,2],1.22)&menor(.4,q[of,0],1.04))]]
 assert top.shape==(4,3),top
 limite=red[:,1].mean()
 ancho=top.min(0);fin=top.max(0)
 # Ancho de la luz real entre el pie de latón y el montante de madera. La
 # regla de montaje incluye también el borde interior del tablero y no solo la red.
 raw=q[indices('molduras')]
 a,b,c=raw.T
 pata=raw[menor(.536,a,.646)&menor(-.057,b,.126)&menor(1.239,c,1.241)]
 tapa=raw[menor(-1.22,a,1.22)&menor(.273,b,.279)&menor(1.159,c,1.163)]
 assert len(pata)>=3 and len(tapa)>=2
 # El centro del adorno de la bóveda se localiza por interpolación desde el
 # atlas, independientemente de los ejes de la pletina de montaje.
 centro=[]
 for ind in plantas['oficio']:
  t=p[ind];uv=v[ind]*2048.
  if t[:,2].min()<8 or t[:,0].max()<-1.7 or t[:,0].min()>1.7:continue
  if (uv[:,1]>675).any():continue
  w=np.linalg.solve(np.vstack((uv.T,[1,1,1])),[1024,336,1])
  if min(w)>=-.0001:centro.append(w@t)
 assert centro and np.max(np.ptp(centro,0))<.003
 punto=np.mean(centro,0)[:2]
 raw=p[indices('molduras')]
 base=raw[(abs(raw[:,0])<.77)&(abs(raw[:,1])<.78)&(abs(raw[:,2]-8.759)<.0008)]
 assert len(base)>=4,(d,len(base))
 placa=(base.min(0)+base.max(0))[:2]*.5
 # Contar los lados a partir de las posiciones del vidrio de cada lámpara.
 lamparas={}
 for x,y,z in [(-3.82,-2.59,5.608),(-3.82,3.386,5.599),(3.82,3.386,5.581),(3.82,-2.59,5.588),(-15.148,.219,3.719),(-9.554,.219,3.719)]:
  vec=p[indices('molduras')]-[x,y,z]
  r=np.linalg.norm(vec[:,:2],axis=1)
  idl=menor(.170,r,.23)&menor(-.16,vec[:,2],-.015)
  pts=np.unique(np.round(vec[idl],5),axis=0)
  # El plato y el globo comparten cota en la unión. Separar los dos radios.
  lab=Counter(zip(pts[:,2],np.round(np.linalg.norm(pts[:,:2],axis=1),3)))
  lamparas[str((x,y))]=max(lab.values())
 return dict(modelo=sha(path),vertices=len(p),triangulos=sum(map(len,plantas.values())),libro=dict(minimo=ancho,maximo=fin,cota_reja=limite,
  reja_mm=(ancho[1]-limite)*1000,pie_mm=(ancho[0]-pata[:,0].max())*1000,borde_mm=(tapa[:,1].max()-fin[1])*1000),
  roseta=dict(centro=punto,anclaje=placa,excentricidad_mm=np.linalg.norm(placa-punto)*1000),opalinas=lamparas)
def verificar(origen,actual,root):
 a,b=medir(origen),medir(actual)
 for d in (a,b):print(d,flush=True)
 assert a['libro']['reja_mm']<0 and a['libro']['pie_mm']<0 and a['roseta']['excentricidad_mm']>240
 assert b['libro']['reja_mm']>25 and b['libro']['pie_mm']>15 and b['libro']['borde_mm']>7
 assert b['roseta']['excentricidad_mm']<6
 assert set(a['opalinas'].values())=={7} and set(b['opalinas'].values())=={12}
 assert b['vertices']<32768
 save(T/root/'interior.json',dict(antes=a,despues=b))
if __name__=='__main__':verificar(*sys.argv[1:])
