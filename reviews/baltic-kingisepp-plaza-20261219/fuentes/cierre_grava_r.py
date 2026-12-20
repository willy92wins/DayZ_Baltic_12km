"""Alturas y control de brotes sobre las superficies trianguladas, con muestras de la versión anterior."""
from cotas_r import *
import plaza as pk
from collections import Counter
from scipy.spatial import cKDTree
from lote_k import *
def capas(obra,k):
 lote=pk.T/obra
 o=read(lote/'pieza.json')['ficheros'][PIEZAS[k]]
 p=lote/'native/output'/(PIEZAS[k]+'.p3d')
 assert sha(p)==o['odol']
 l=od.ODOL.from_bytes(p.read_bytes(),strict=True).lods[0]
 res=['']*len(l.faces)
 for s in l.sections:
  n=l.textures[s.texture_index].replace(chr(92),'/').split('/')[-1]
  for j in s.get_face_indices(l.faces):
   assert not res[j]
   res[j]=n
 assert all(res)
 return np.repeat(res,[len(t.vertex_indices)-2 for t in l.faces])

def perimetro(archivo):
 # El objeto de paso no contiene las marcas de grava ni la vegetación.
 q=archivo['K04_paso']
 a=taller('K02',q[:,:,:2]);d=q[:,:,2]-cota(q[:,:,:2])
 box=unir(a,.00001)
 c=Counter()
 for tri in a:
  for i in range(3):c[tuple(sorted([tuple(tri[i-1]),tuple(tri[i])]))]+=1
 assert set(c.values())=={1,2}
 v=[]
 for tri,dz in zip(a,d):
  for i in range(3):
   u,w=tri[i-1],tri[i]
   if c[tuple(sorted([tuple(u),tuple(w)]))]!=1:continue
   x,y=(u+w)*.5
   # Borde del patio desde las oficinas hasta la farola, sin escaleras.
   if (-9.83<x<10.33 and y>8.57 and abs(x)>1.86) or (10.91<x<13.52 and 6.41<y<8.385):
    v.append([x,y,.5*(dz[i-1]+dz[i]),np.linalg.norm(w-u)])
 v=np.array(v)
 assert len(v)>35 and v[:,3].sum()>18.9
 assert d.min()>.002 and d.max()<.0251
 apoyos=[(7.419+x,7.19+y)for x in [2.594,-.341,-2.594]for y in [.88,-.907]]
 assert all(box.covers(sh.box(x-.19,y-.198,x+.19,y+.198))for x,y in apoyos)
 return dict(area=box.area,muestras=len(v),saliente=box.covers(sh.Point(13.073,7.19)),min_m=v[:,2].min(),max_m=v[:,2].max(),media_m=np.average(v[:,2],weights=v[:,3]),metros=v[:,3].sum(),pies=len(apoyos))
def circunscribir(q,k,actual,anterior):
 # Si cambian caras ajenas a las dos franjas principales, admitir únicamente
 # brotes o la pestaña vertical del anexo existente bajo la rampa sur.
 mask=q[:,:,1].mean(1)<5.71 if k=='K04'else q[:,:,1].mean(1)>.9
 if not np.any(mask):return {}
 sel=mask
 assert np.ptp(q[sel],axis=1).max()<3.35
 labels=np.concatenate([anterior,actual])
 assert len(labels)==len(q)
 hierba=mask&(labels=='brotes_ca.paa')
 if np.any(hierba):assert np.max(np.ptp(q[hierba],axis=1))<1.17
 otro=mask&~hierba
 if np.any(otro):
  assert k=='K04'and set(labels[otro])=={'concrete_old_co.paa'}
  low,high=q[otro].min((0,1)),q[otro].max((0,1))
  assert np.all(low>[-20.22,2.60,-1.69]) and np.all(high<[-13.55,5.1,-1.35]),(low,high)
 return {str(k):int(n) for k,n in Counter(labels[mask]).items()}
def comprobar(obra,estado,plan):
 from cuadra_r import crear,ADIC
 old=pk.T/'pasos4'
 assert read(old/'obra.json')['geometria']==firma(old/'caras.npz')
 assert read(obra/'obra.json')['geometria']==firma(obra/'caras.npz')
 visto=read(pk.EV/'visita25/prueba.json')
 assert visto['mapa']=='f64e086020fb2c465fc043eea00ed0c49117812c9c6613f185a5bb90cb2ca149'and visto['liberado']
 assert read(pk.T/'entrega4'/pk.MAN)['mapa']==visto['mapa']
 lods=read(obra/'lods.json')
 rehechos=read(obra/'rehechos.json')
 x=np.load(old/'caras.npz');y=np.load(obra/'caras.npz')
 a,b=perimetro(x),perimetro(y)
 assert a['saliente'] and not b['saliente'] and 4.36<a['area']-b['area']<4.38
 assert .0249<a['min_m'] and b['max_m']<.01 and b['media_m']<a['media_m']*.3
 brotes={}
 for i,k in ADIC.items():
  assert rehechos[i]==lods[i]['mlod']==read(estado/'pieza.json')['ficheros'][PIEZAS[i]]['mlod']
  assert np.array_equal(x[i+'_geo'],y[i+'_geo'])
  if k=='K01':
   # La serialización de ODOL puede reordenar caras. Mantener todos los vértices y la orientación.
   assert Counter(v.tobytes()for v in x[i+'_paso'])==Counter(v.tobytes()for v in y[i+'_paso'])
  suelo=unir(y[i+'_paso'],.00001)
  vis=y[i+'_vis']
  tex=capas(estado.name,i)
  puntos=vis[tex=='brotes_ca.paa'].reshape(-1,3)
  kd=cKDTree(puntos)
  centros=[];minimos=[]
  for g,s,p,u in crear(i,1).faces:
   if not g.startswith('Hierba nacida al abrigo')or s!='brotes':continue
   pie=p[np.argsort(p[:,2])[:2]]
   globales=np.c_[calle(k,pie[:,:2]),pie[:,2]+POSE[k][2]]
   minimos.extend(kd.query(globales)[0])
   centros.append(globales[:,:2].mean(0))
  centros=np.unique(centros,axis=0)
  sitio=sh.distance(sh.points(centros),suelo)
  assert len(sitio)>29 and np.min(sitio)>.035 and max(minimos)<.0008,(i,len(sitio),min(sitio),max(minimos))
  brotes[i]=dict(raices=len(sitio),menor_distancia_losa_m=np.min(sitio),error_max_odol_m=max(minimos))
  print(i,brotes[i],flush=True)
 a0=dict(geometria=firma(obra/'caras.npz'),rehechos=rehechos,comparado_con=visto['mapa'],mundo=read(plan/'wrp.json')['wrp'],antes=a,despues=b,raices=brotes,colisiones_iguales=True)
 save(obra/'canto.json',a0)
 print(b,flush=True)
if __name__=='__main__':comprobar(*(pk.T/q for q in sys.argv[1:]))
