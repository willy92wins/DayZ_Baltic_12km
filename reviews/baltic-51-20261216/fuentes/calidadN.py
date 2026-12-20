from editaN import *
from contrastar51 import reimport,simil
def alerts(r):
 if r['id']==16817669:
  prev=read(D/'K2/verificadosODOL/16817669.json')
  # Se mantiene el error de cuantización del peso Multi y se contrasta en téxeles.
  assert r['error_uv_m']==prev['error_uv_m'] and r['error_uv_m'][1]*N/marcoN('ZHEL')[2]<.60
  x=r['distancias_m'];q=[e[3]for e in r.get('otras_caras',[])]
  return min(x+q)<0 or max(x+q)>.00004 or r['desfase_centro_m']>.00004 or r['error_uv_m'][0]>.03 or r['n_asignadas']!=r['asignados']
 return contrastar51.alerts(r)
import shapely as sh
import gc
def incluido(a,b):
 if len(a)==0:return 0.
 assert len(b)>=len(a)
 d0=np.vstack([np.roll(b,j,axis=1)for j in range(3)]).reshape(-1,9)
 e=cKDTree(d0).query(a.reshape(-1,9),p=np.inf)[0]
 return float(np.max(e))
def rodado(root,i,r):
 o,b=reimport(i,root);p=pos(i);ref=odol(i)
 assert len(o.lods)==len(ref.lods)==3
 assert r['antes']==code(data(model(i)))and r['mlod']==sha(root/'project/tramos'/Path(model(i)).name)
 assert pesos.replace('/','\\').encode()in b.lower()
 r=r.copy()
 r['despues']=code(b)
 r['desfase_centro_m']=float(np.max(abs(xyz(o.model_info.bounding_center)-xyz(ref.model_info.bounding_center))))
 if i==19399028 and 'centro_local_compensado' in r:
  assert np.array_equal(r['centro_local_compensado'],xyz(ref.model_info.bounding_center))
  r['diferencia_centro_local_m']=r['desfase_centro_m']
  r['desfase_centro_m']=float(np.max(abs(xyz(o.model_info.bounding_center))))
 t0=terrenoN(i).copy()
 flip=np.cross(t0[:,1]-t0[:,0],t0[:,2]-t0[:,0])[:,1]<0.
 t0[flip]=t0[flip,::-1]
 eq=[];rest=[]
 for n,(pre,post)in enumerate(zip(ref.lods,o.lods)):
  def sel0(t):
   if n==0:return not (visual(t)or 'grass'in t)
   if n==2:return not car(t)
   return True
  a=triangles(i,pre,sel0);q=triangles(i,post,sel0)
  if n==1:
   assert len(q)==len(a)+len(t0)*8
   eq.append([n,len(a),len(q),incluido(a,q)])
   match=min(incluido(t0,q),incluido(t0[:,::-1],q))
   eq.append([11,len(t0),len(q),match])
   continue
  eq.append([n,len(a),len(q),simil(a,q)])
  match=visual if n==0 else car
  a=triangles(i,pre,match);q=triangles(i,post,match)
  assert len(a)+len(t0)==len(q),(i,n,len(a),len(t0),len(q))
  rest.append(simil(np.vstack([a,t0]),q))
  if n==2:
   v=triangles(i,pre,lambda t:'asphalt'in t);w0=triangles(i,post,lambda t:'asphalt'in t)
   eq.append([12,len(v),len(w0),simil(v,w0)])
 assert len(o.lods[1].named_selections)==len(ref.lods[1].named_selections)+len(t0)
 r['otras_caras']=eq;r['distancias_m']=rest
 k=orden[i];l=o.lods[0]
 fs=[f for s in l.sections if s.material_index>=0 and l.materials[s.material_index].material_name.lower().replace('\\','/')==capa for f in sel(l,s)]
 r['n_asignadas']=len(fs)
 assert len(fs)>0
 vv0=np.unique([j for f in fs for j in f.vertex_indices])
 verts=np.array([xyz(q)for q in l.vertices])[vv0]+pose(i)[3]
 u0,u1=[np.array(u.uv_data).reshape(-1,2)[vv0]for u in l.uv_sets]
 x,z,width=marcoN(k)
 proj=verts[:,::2]/[4.8,-4.8]-np.round(np.array([x,z])/[4.8,-4.8])
 fine=np.max(abs(proj-u0))*4.8
 xy=(u1*dim-tilepos(k))/N
 position=[x,z]+(xy-.5)*[width,-width]
 delta=np.max(abs(position-verts[:,::2]))
 r.update(error_uv_m=[float(fine),float(delta)],lods=[len(l.faces)for l in o.lods],serie='arcén')
 return r
def examinados(ls):
 fijar();rv=read(salida/'fuentes.json');rv.update(read(salida/'taludes.json'))
 for n in ('geo','verificadosODOL'):(salida/n).mkdir(exist_ok=True)
 d={}
 for i in ls:
  f=salida/'verificadosODOL'/(str(i)+'.json')
  if f.exists():r=read(f)
  else:
   if i in ext:r=rodado(salida,i,rv[str(i)])
   else:
    contrastar51.capa=capaN if orden[i]in claras else capa
    r=contrastar51.verify_one(salida,i,rv[str(i)])
   save(f,r)
  d[i]=r
  if alerts(r):
   print(i,'avisos',np.round(r['distancias_m'],6),r['desfase_centro_m'],[r['asignados'],r['n_asignadas']],np.round(r['error_uv_m'],5),r.get('otras_caras'),flush=True)
  elif len(d)%10==0:print(len(d),'ok',flush=True)
  if len(d)%10==0:gc.collect()
 print('Controles',len(d),'revisar',len([i for i,r in d.items()if alerts(r)]),flush=True)
 assert not any(alerts(v)for v in d.values())
def lineal(t,point):
 u,v,w=t.transpose(1,0,2);a=v-u;b=w-u
 x,z=(point-u[:,::2]).T
 det=a[:,0]*b[:,2]-a[:,2]*b[:,0]
 return u[:,1]+(a[:,1]*(x*b[:,2]-z*b[:,0])+b[:,1]*(z*a[:,0]-x*a[:,2]))/det
def diferencia(pav,g,por_encima=None):
 # La resta de dos planos es lineal en cada solape. Comprobar todos sus vértices.
 def polys(t):
  a=sh.polygons(t[:,:,::2])
  take=sh.area(a)>1.e-7
  return a[take],t[take]
 A,p=polys(pav);B,q=polys(g)
 if por_encima is not None:
  superior=sh.union_all(polys(por_encima)[0])
  visible=sh.difference(A,superior)
  A=visible
 ix,jx=sh.STRtree(B).query(A,predicate='intersects')
 pol=sh.intersection(A[ix],B[jx]);f=sh.area(pol)>1.e-8
 pts,k=sh.get_coordinates(pol[f],return_index=True)
 if not len(pts):return dict(intersecciones=0,vertices=0,holgura_m=None,punto=[])
 lev=lineal(p[ix[f][k]],pts)-lineal(q[jx[f][k]],pts)
 y=int(np.argmin(lev))
 return dict(intersecciones=int(f.sum()),vertices=len(pts),holgura_m=float(lev.min()),punto=pts[y].tolist())
def firme_libre():
 fijar();report={}
 for k,ls in nuevas.items():
  x,z,L=arcenesN.parcelas[k]
  d=arcenesN.obra(k,round(L/.083))
  R,ids,p,q=arcenesN.localroads('COMUNA'if k=='COMUNA'else 'A120',222. if k=="A12W"else 149.)
  layers=[];oldbase=[]
  for i in ids:
   if '/pavement/'not in model(i):continue
   old=odol(i)
   if not len(old.lods[0].faces):continue
   dest=oldbase if i in (19395776,19395777)else layers
   dest.append(triangles(i,old.lods[-1],lambda t:'asphalt'in t))
  W=np.vstack(layers)
  t=np.vstack([terrenoN(i)for i in ls])
  g=raster(t,x,z,d['step'],len(d['x']))
  dif=np.maximum(g-d['top'],0.)
  rain=(d['water'])
  planted=np.array([p['actual'][::2]for p in d['plants']])
  test=medio.eval2(d,dif,*planted.T)
  report[k]=dict(diferencia(W,t),plantas=len(planted),alza_raiz_m=float(test.max(initial=0.)),agua_m=float(dif[rain].max(initial=0.)),superficie_m2=float((dif>.025).sum()*d['step']**2))
  if oldbase:
   visible=diferencia(np.vstack(oldbase),t,W)
   report[k]['base_que_sobresale_de_la_plataforma']=visible
   report[k]['base_bajo_calzada']=diferencia(np.vstack(oldbase),t)
   if visible['holgura_m'] is not None:assert visible['holgura_m']>.041,(k,visible)
  print(k,report[k],flush=True)
  assert np.max(test,initial=0.)<.037 and not (dif[rain]>.001).any()
  assert report[k]['holgura_m']>.041
 save(salida/'despeje.json',report)
if __name__=='__main__':
 if 'ancho'in sys.argv:firme_libre()
 else:examinados(list(map(int,sys.argv[1:]))or idsN)
