from tBanda import *
from sBTaller import blank,patch,volumen,tria,rm,rw,flow,fluid,vertices,setbounds,couple,arena,capaN,pesos,capa,enlace
from sAcabado import UVrojo
from secciones import native
import gc
def materiales():
 for name in (capaN,arena,capa):
  enlace(S/'project'/name,T/'project'/name)
 for name in [editaN.oldmat,editaN.oldmat.replace('.rvmat','_mask.paa')]:
  enlace(root/'project'/name,T/'project'/name)
def normales(i,h,p):
 # Una misma pendiente para la grava que asoma por ambos lados de una costura.
 # Usar el relieve visible (incluidos los vecinos y las islas), sin alterar la
 # orientación de las rocas, la lámina ni los componentes de la calzada.
 k=destinos[i];x,z,rx,rz=sitios[k]
 d=terreno(k)
 step=d['step']
 a=ndi.gaussian_filter(d['techo'],.239/step)
 dz,dx=np.gradient(a,step)
 pairs=np.unique([(v.point_index,v.normal_index)for f in h.faces if visual(f.texture.lower())for v in f.vertices],axis=0)
 xx=points(h)[pairs[:,0]]+p
 radius=np.hypot((xx[:,0]-x)/rx,(xx[:,2]-z)/rz)
 use=radius<1.11
 pts=xx[use];px,py,pz=pts.T
 idx=pairs[use,1]
 assert len(idx)==len(set(idx))
 assert not set(idx).intersection(v.normal_index for f in h.faces if not visual(f.texture.lower())for v in f.vertices)
 fn=lambda g:eval2(d,g,px,pz)
 ey=fn(d['techo'])
 weight=(1.-fade((radius[use]-.822)/.282))*(1.-fade((abs(py-ey)-.054)/.24))
 prev=np.asarray(h.facenormals)[idx]
 desired=np.c_[fn(dx),np.full(len(px),-1.),-fn(dz)]
 assert np.max(prev[:,1],initial=-1.)<-.15
 desired/=np.linalg.norm(desired,axis=1)[:,None]
 out=prev+(desired-prev)*weight[:,None]*.923
 out/=np.linalg.norm(out,axis=1)[:,None]
 assert np.all(out[:,1]<0.)
 for j,b,w in zip(idx,out,weight):
  if w>0.:h.facenormals[j]=tuple(b)
 return int((weight>0.).sum())
def fabricar(i,k):
 old=compS[str(i)]
 assert old['despues']==catS['modelos'][str(i)]['despues']
 rec=dict(old,id=i,sector=k,modelo=s.nombre(i),fuenteS=old['mlod'],prefinal=old['despues'],material=arena)
 for key in ('despues','caras_esperadas','caras_publicadas','geometria_superior','diferencia_agua_m','distancias_m','error_uv_m','n_asignadas','lods','desfase_centro_m'):
  rec.pop(key,None)
 m=comprueba(i)
 p=origen(i)
 if i in (16826258,16826259):
  g,w,t,u=proyecto(i)
  assert np.array_equal(g,t)
  prior=m.lods[0].properties
  m=blank(False)
  h,mg,mem,rd=m.lods
  h.properties.update(prior)
  tria(h,w,p,flow,fluid,8.);tria(rd,u,p,rw)
  patch(h,g,p,k);volumen(mg,t,p,maxdepth=2.4);tria(rd,t,p,rm)
  rec.update(nuevos=len(g),asignados=len(g),hierba=0)
 else:
  h=m.lods[0];mg=m.lods[-3];rd=m.lods[-1]
  if k=='KUREYA':
   rec['asignados']=UVrojo(h,k,p)
  if i in pasosT:
   src=T/f'aportes/{i}.npy'
   t=np.load(src);assert sha(src)==read(T/'relieve.json')['obra'][pasosT[i]]['sha']
   patch(h,t,p,k);volumen(mg,t,p,maxdepth=2.4);tria(rd,t,p,rm)
   rec['asignados']+=len(t)
   rec.update(nuevos_T=len(t))
 plants=read(T/'brotes.json')[str(i)]
 if plants.get('cantidad'):
  f=T/f'plantas/{i}.npy'
  assert sha(f)==plants['huella']
  old=points(h)
  n=int(brotes(h,p,np.load(f),i+25515))
  assert n==plants['cantidad']
  rec.update(brotes_T=n,hierba=n+rec.get('hierba',0))
  if i>=19000000:
   assert np.array_equal(points(h).min(0),old.min(0))and np.array_equal(points(h).max(0),old.max(0))
 if i<19000000:
  assert len(m.lods)==4
  rec['normales_T']=normales(i,h,p)
  if len(mg.points):vertices(h,[points(mg).min(0),points(mg).max(0)])
  rec['centro']=setbounds(h,np.zeros(3)).tolist()
  if i in (16826258,16826259):couple(m)
  if not (T/f'plan/{i}.npz').exists():s.graba_plan(T,i,proyecto(i))
 s.cerrar(i,m,T,rec)
def tallar():
 cambios();materiales()
 for i,marca in actores.items():
  if not(T/f'reglas/{i}.json').exists():
   fabricar(i,marca);gc.collect()
 print('muestras',len(list((T/'reglas').glob('*.json'))))
def cocer():
 assert len(list((T/'reglas').glob('*.json')))==len(actores)
 assert sha(T/'project'/pesos)==read(T/'mezcla.json')['mascara']
 if not(T/'native.log').exists():native(T)
if __name__=='__main__':cocer()if 'cocer'in sys.argv else tallar()
