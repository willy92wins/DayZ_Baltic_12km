from sBTaller import *
from sBLector import legibles
from fuenteS import Pub
import editaN
import arcenesN
from contrastar51 import reimport
from scipy.spatial import cKDTree
sd=D/'Sd'
gr=editaN.ext
R0=read(root/'comparado.json')
assert not set(map(str,gr))&set(read(root/'compatibilidadR.json')['piezas_identicas'])
@lru_cache(3)
def banca(k):
 d=arcenesN.obra(k,round(arcenesN.parcelas[k][2]/.136))
 gg=np.vstack([q for i in editaN.nuevas[k]for q in (editaN.taludes(i),editaN.terrenoN(i))if len(q)])
 return d,gg
def banda(i,k,h,p):
 d,G=banca(k)
 t=np.vstack([editaN.terrenoN(i),editaN.taludes(i)])
 rng=np.random.default_rng(i+373)
 a=abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])*.5
 ts=t[rng.choice(len(t),min(3800,round(a.sum()*20.)),p=a/a.sum())]
 q=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(ts)),ts)
 x,y,z=q.T
 def at(a):return editaN.medio.eval2(d,a,x,z)
 dist=at(d['d']);existing=at(d['top'])
 old=points(h)+p
 ix0=np.array([v.point_index for f in h.faces if 'grass'in f.texture.lower()for v in f.vertices],int)
 fringe=(y-alturas(x,z))
 blend=.27*np.sin(x*.96+z*2.35)+.25*np.cos(x*1.6-z*1.7)+.21*np.sin(2.74*x-2.6*z)+.27*np.sin(.847*x-.64*z)
 keep=(y>existing-.026)&(dist>.631)&(dist<3.86)&(at(d['slab'])<y-.053)&(at(d['water'].astype(float))<.01)&(fringe>-.009)&(fringe<1.46)
 keep&=blend>np.where(fringe<.33,-.184,.026)+np.maximum(.0,1.08-dist)
 v=[.461,.14,.461]
 keep&=np.all((q>old.min(0)+v)&(q<old.max(0)-[.461,.484,.461]),axis=1)
 if len(ix0):keep&=cKDTree(old[ix0][:,::2]).query(q[:,::2])[0]>.206
 c=q[keep]
 if not len(c):return 0,None
 top=calc(G,c[:,::2])
 c=c[abs(top-c[:,1])<.009]
 chosen=[];limit=min(123,max(19,round(a.sum()*.435)))
 for b in c:
  if len(chosen)>=limit:break
  if chosen and np.linalg.norm(np.array(chosen)[:,::2]-b[::2],axis=1).min()<.305:continue
  chosen.append(b)
 if not chosen:return 0,None
 x,y,z=np.array(chosen).T
 count=int(brotes(h,p,chosen,i+12131))
 assert np.array_equal(old.min(0),(points(h)+p).min(0))and np.array_equal(old.max(0),(points(h)+p).max(0))
 return count,float(at(d['d']).min())
def fuente(i,f):
 r=R0[str(i)].copy()
 assert r['sector']==gr[i]and r['id']==i
 b=f.read('mlod/'+model(i))
 assert code(b)==catR['modelos'][str(i)]['fuente']==r['mlod']
 m=py.P3D(io.BytesIO(b));del b
 assert len(m.lods)==3
 h,g,rd=m.lods
 p=pose(i)[-1]if 'centro_local_compensado'in r else pos(i)
 fs=[f for f in h.faces if f.material.lower().replace('\\','/')==capa]
 assert len(fs)==r['asignados']
 for a in fs:a.material=arena.replace('/','\\')
 n,dist=banda(i,gr[i],h,p)
 r.update(material=arena,fuenteR=r['mlod'],prefinal=r.pop('despues'),brotes_S=n,distancia_min_eje_hierba_a_calzada_m=dist,hierba=r['hierba']+n)
 cerrar(i,m,sd,r)
def control(i):
 a=read(sd/f'reglas/{i}.json')
 assert a['mlod']==sha(sd/'project/tramos'/Path(model(i)).name)
 b=(root/'native/output'/Path(model(i)).name).read_bytes()
 assert code(b)==a['prefinal']
 cp=od.ODOL.from_bytes(b,strict=True);o,b=reimport(i,sd)
 assert len(cp.lods)==len(o.lods)==3 and not cp.lod_errors
 assert np.max(abs(xyz(o.model_info.bounding_center)-xyz(cp.model_info.bounding_center)))==0
 legibles(i,o,a)
 dif=[]
 for j in range(3):
  def ver(tex):return j>0 or 'grass'not in tex
  v,t=[triangles(i,u.lods[j],ver) for u in (cp,o)]
  e=simil(v,t)
  assert e==0.,(i,j,e)
  dif.append([j,len(v),len(t),e])
 assert len(cp.lods[1].named_selections)==len(o.lods[1].named_selections)
 assert pesos.replace('/','\\').encode()in b.lower()
 a.update(despues=code(b),comparado_con_R=dif)
 return a
if __name__=='__main__':
 cambios()
 if not(sd/'project'/arena).exists():material(sd)
 with zipfile.ZipFile(Pub/'Riberas51-R.zip')as f:
  for i in gr:
   if not(sd/f'reglas/{i}.json').exists():fuente(i,f);gc.collect()
 if not(sd/'native.log').exists():native(sd)
 dt={str(i):control(i)for i in gr}
 save(sd/'comparado.json',dt)
 print('accesos',len(dt),[sum(r['comparado_con_R'][j][1] for r in dt.values())for j in range(3)],'hierba',sum(r['brotes_S']for r in dt.values()))
