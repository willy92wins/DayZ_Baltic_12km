from tTaller import *
from sBLector import lados,legibles,par,simil,normalized,lector,real
from sBTaller import incluido
from contrastar51 import reimport
import costurasR
def boca(i,out=sb):
 p=read(out/f'reglas/{i}.json')
 assert p['modelo']==nombre(i) and p['antes']==code(data(model(i)))
 assert p['mlod']==sha(out/'project/tramos'/Path(nombre(i)).name)
 b=(out/'native/output'/Path(nombre(i)).name).read_bytes()
 ob=od.ODOL.from_bytes(b,strict=True)
 assert not ob.lod_errors and len(ob.lods)==4
 rest=float(np.max(abs(xyz(ob.model_info.bounding_center))))
 assert rest<.00004,(i,rest)
 if p['asignados']:
  assert pesos.replace('/','\\').encode()in b.lower()
  legibles(i,ob,p)
 plan=list(np.load(out/f'plan/{i}.npz').values())
 lo,mg,mem,rd=ob.lods
 actual=[lados(i,l,t)for l,t in [(lo,visual),(lo,lector.agua),(rd,car),(rd,pond)]]
 d=[simil(normalized(g),t)for g,t in zip(plan,actual)]
 gg=lados(i,mg,lambda t:True)
 t=actual[0]
 old=(S/'native/output'/Path(nombre(i)).name).read_bytes()
 assert code(old)==compS[str(i)]['despues']
 original=od.ODOL.from_bytes(old,strict=True)
 viejas=lados(i,original.lods[1],lambda t:True)
 assert len(viejas)==9964 and incluido(viejas,gg)==0.
 p['antiguas']=len(viejas)
 t=np.load(T/f'aportes/{i}.npy')
 if min(d)<0. or max(d)>.00004 or len(gg)!=len(t)*8+len(viejas):print('atención',i,list(map(len,plan)),list(map(len,actual)),d,len(gg));return None
 t=normalized(t)
 q=min(incluido(t,gg),incluido(t[:,::-1],gg))if len(t)else 0.
 assert q<.00004
 p.update(despues=code(b),desfase_centro_m=rest,geometria_superior=q,caras_esperadas=list(map(len,plan)),caras_publicadas=list(map(len,actual)),distancias_m=d)
 save(out/f'verificadosODOL/{i}.json',p)
 f=out/f'geo/{i}.npz';f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():np.savez(f,*actual)
 assert all(np.array_equal(a,b)for a,b in zip(np.load(f).values(),actual))
 return p

def acceso(i):
 a=read(T/f'reglas/{i}.json')
 assert a['mlod']==sha(T/'project/tramos'/Path(model(i)).name)
 b=(S/'native/output'/Path(model(i)).name).read_bytes()
 assert code(b)==a['prefinal']
 cp=od.ODOL.from_bytes(b,strict=True);o,b=reimport(i,T)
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
 a.update(despues=code(b),comparado_con_S=dif)
 return a

@lru_cache(88)
def nuevaT(i):
 f=T/f'geo/{i}.npz'
 if not f.exists():return comp(i)
 return list(np.load(f).values())
def comprobar():
 cambios()
 rec={}
 for i in actores:
  a=str(i);f=T/f'verificadosODOL/{i}.json'
  if f.exists():r=read(f)
  elif i>=19000000:
   r=acceso(i);save(f,r)
  elif i==16817686:r=boca(i,T)
  else:r=par(i,T)
  if r is None:continue
  assert r['prefinal']==compS[a]['despues'] and r['despues']==sha(T/'native/output'/Path(s.nombre(i)).name)
  assert r['fuenteS']==compS[a]['mlod']and r['despues']!=r['prefinal']
  if i<19000000:
   v=comp(i);u=nuevaT(i);t=proyecto(i)
   assert all(0<=simil(normalized(g),h)<.00004 for g,h in zip(t,u))
   if i not in (16826258,16826259):
    ix=(1,3)if i in pasosT else (0,1,2,3)
    r['igual_S']={str(j):simil(v[j],u[j])for j in ix}
    assert all(0<=x<.00004 for x in r['igual_S'].values()),(i,r['igual_S'])
  rec[a]=r;gc.collect()
  print(i,r.get('distancias_m',r.get('comparado_con_S')),flush=True)
 assert len(rec)==len(actores)
 save(T/'cotejoT.json',rec)
def continuacion():
 cambios()
 actual=pruebaK({i:nuevaT(i)for i in k.ki})
 c=[k.id_prev,*k.ki,k.id_next]
 for idx in (1,3):
  st=[costurasR.medir(i,j,idx,nuevaT)for i,j in zip(c,c[1:])]
  polys=[sh.union_all(sh.polygons(nuevaT(i)[idx][:,:,::2].astype('f4').astype(float)))for i in c]
  overlap=[float(f.intersection(j).area)for f,j in zip(polys,polys[1:])]
  poly=sh.union_all(polys)
  print('Kureya',idx,'puntas',[(r['n'],r['motor_xz'],r['motor_y'])for r in st],poly.geom_type,'solapes',overlap)
  assert poly.is_valid and poly.geom_type=='Polygon'and not poly.interiors
  if idx==1:assert all(r['n']==2 and r['motor_xz']==r['motor_y']==0. for r in st)
  assert all(q0['n']>=2 or dz>0.01 for q0,dz in zip(st,overlap))
  assert all(f.distance(j)<.00001 for f,j in zip(polys,polys[1:]))
  actual.setdefault('juntas',{})[str(idx)]=dict(coordenadas=st,solapes_m2=overlap)
 assert actual['apoyo']['cubiertos_ahora']>=actual['apoyo']['cubiertos_antes']
 z=prueba_rapida('Z',{i:nuevaT(i) for i in nuevos['Z']+orillas['Z']})
 for idx,wid in [(0,2.2),(2,1.75)]:
  assert z[idx][0]>=wid and z[idx][3]==0 and z[idx][2]>.062
 return actual,{str(i):v for i,v in z.items()}
if __name__=='__main__':
 comprobar()
 actual,z=continuacion()
 save(T/'caucesT.json',dict(kureya=actual,zhelcha=z))
