from sPiezas import *
def normalized(t):
 t=t.copy()
 flip=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]<0.
 t[flip]=t[flip,::-1]
 return t
def legibles(i,o,rec,ma=None):
 kind=ma or rec['material']
 k=rec['sector'];l=o.lods[0]
 fs=[f for s in l.sections if s.material_index>=0 and l.materials[s.material_index].material_name.lower().replace('\\','/')==kind for f in sel(l,s)]
 idx=np.unique([j for f in fs for j in f.vertex_indices])
 assert len(idx),(i,kind)
 xyzs=np.array([xyz(q)for q in l.vertices])[idx]@pose(i)[:3]+pose(i)[3]
 u0,u1=[np.array(u.uv_data).reshape(-1,2)[idx]for u in l.uv_sets]
 a,b=uv(k,xyzs[:,::2],True)
 err0=float(np.max(abs(a-u0))*4.8)
 err1=float(np.max(abs(b-u1))*dim*mes(k)[2]/N)
 rec.update(lods=[len(l.faces)for l in o.lods],error_uv_m=[err0,err1],n_asignadas=len(fs))
 assert err0<.03 and err1*N/mes(k)[2]<.67,(err0,err1,i)
 assert len(fs)==rec['asignados']
def soporte(o):
 l=o.lods[3]
 v=np.array([xyz(q)for q in l.vertices])+pose(iT)[3]
 faces=[]
 for j in range(94):
  tag=l.named_selections[j]
  assert tag.name.lower()==f'component{j+1:04d}'
  assert len(tag.selected_vertices)==6 and len(tag.selected_faces)==5
  for f in tag.selected_faces:
   ix=l.faces[f].vertex_indices
   assert set(ix)<=set(tag.selected_vertices)
   for a,b in pairwise(ix[1:]):faces.append(v[[ix[0],a,b]])
 assert len(faces)==752
 return np.stack(faces)
def paso(t,ob):
 a=odol(iT)
 v={}
 for j in range(6):
  if j==3:
   before,after=map(soporte,(a,ob));n=752
  elif j==4:
   before,after=[np.array([xyz(v)for v in h.lods[j].vertices])for h in (a,ob)]
   assert len(before)==len(after)==2 and np.max(abs(before-after))<.00004
   continue
  else:
   before,after=[triangles(iT,h.lods[j],lambda u:True)for h in (a,ob)]
   # Primeras caras mecánicas. Se excluyen de la comparación sólo la grava suplementaria, los guijarros y las hierbas.
   n=[2940,1338,846,0,0,52][j]
   before=before[:n]
   assert len(before)==n
  diff=incluido(before,after)
  print('estructura',j,n,diff)
  if diff>.00004 and j!=3:
   def mec(t):
    if j==5:return t[t[:,:,1].mean(1)>4.5]
    return np.vstack([triangles(iT,h.lods[j],lambda u:not(visual(u)or 'stone_tex' in u or 'grass'in u))for h in []])
   def piezas(h):
    if j==5:return mec(triangles(iT,h.lods[j],lambda u:True))
    top=triangles(iT,h.lods[j],visual)
    return np.vstack([triangles(iT,h.lods[j],lambda u:not(visual(u)or 'stone_tex' in u or 'grass'in u)),top[top[:,:,1].mean(1)>4.5]])
   before,after=map(piezas,(a,ob));print('filtrado',len(before),len(after),simil(before,after))
   assert len(before)==len(after)==n
   diff=simil(before,after)
  assert 0.<=diff<.00004
  v[str(j)]=[n,diff]
 return v
def cotejo(out):
 cambiar(bajo)
 (out/'geo').mkdir(exist_ok=True)
 result={};partes={}
 for i in [iT,*IDs]:
  p=read(out/f'reglas/{i}.json');q=read(root/'comparado.json').get(str(i))
  assert p['mlod']==sha(out/'project/tramos'/Path(model(i)).name) and p['antes']==code(data(model(i)))
  if q:assert p['prefinal']==q['despues']
  ob,b=reimport(i,out)
  assert pesos.replace('/','\\').encode()in b.lower()
  rest=np.max(abs(xyz(ob.model_info.bounding_center)-xyz(odol(i).model_info.bounding_center)))
  assert rest<.00004
  legibles(i,ob,p)
  actual=geom(i,ob)
  plan=list(np.load(out/f'plan/{i}.npz').values())
  d=[simil(normalized(g),t)for g,t in zip(plan,actual)]
  print('actual',i,d,flush=True)
  assert 0.<=min(d) and max(d)<.00004
  if i==iT:p['tren']=paso(actual,ob)
  gg=triangles(i,ob.lods[-3],lambda t:True)
  t=actual[0]
  q=min(incluido(t,gg),incluido(t[:,::-1],gg))
  print('componentes',i,q,len(gg));assert q<.00004
  assert len(gg)==len(t)*8+(752 if i==iT else 0)
  p.update(despues=code(b),desfase_centro_m=float(rest),geometria_superior=q,caras_esperadas=list(map(len,plan)),caras_publicadas=list(map(len,actual)),distancias_m=d)
  result[str(i)]=p;partes[i]=actual
  save(out/f'verificadosODOL/{i}.json',p)
  f=out/f'geo/{i}.npz'
  if not f.exists():np.savez(f,*actual)
  assert all(np.array_equal(a,b)for a,b in zip(np.load(f).values(),actual))
 m0=metric({},False)
 m1=metric(partes,False)
 for key in ['vista','contacto']:
  stat=m1[key]
  assert stat['ancho_m'][0]>(2.11 if key=='vista'else 1.90)and stat['expuesto_max_m']<-.018
  assert stat['centro_cambio_m']<.01 and stat['cambio_lateral_m']<.04
  assert len(stat['grupos_m2'])==1 and stat['picos'][0][2]<21.
  assert stat['hilo']['hueco_max_m']<1e-8 and stat['hilo']['profundidad_minima_m']>m0[key]['hilo']['profundidad_minima_m']
  assert stat['hilo']['altura_libre_minima_m']>=m0[key]['hilo']['altura_libre_minima_m']-.00004
  grouped={}
  for i in ribS:
   m=partes[i]if i in partes else final(i)
   grouped[i]=[v.astype('f4').astype(float)for v in m]
  j=1 if key=='vista'else 3
  polys=[sh.union_all(sh.polygons(grouped[i][j][:,:,::2]))for i in ribS]
  fsum=sh.union_all(polys)
  edges=[s.intersection(t).area for s,t in pairwise(polys)]
  print('juntas',key,fsum.geom_type,edges,[(r['n'],r['motor_xz'],r['motor_y'])for r in stat['juntas']])
  assert fsum.geom_type=='Polygon'and fsum.is_valid and not fsum.interiors
  if j==1:assert all(r['n']==2 and r['motor_y']==r['motor_xz']==0. for r in stat['juntas'])
  else:assert all(r['n']>=2 or oc>.01 for r,oc in zip(stat['juntas'],edges))
  stat['solape_juntas_m2']=edges
 for a,b in zip(m0['anclajes'],m1['anclajes']):
  assert min(b['penetracion_m'])>=min(a['penetracion_m'])-.00004 and len(a['penetracion_m'])==len(b['penetracion_m'])
 save(out/'prueba.json',dict(antes=m0,ahora=m1,origen_hilo=sha(w/'reviews/baltic-cruces-20261214/evidencia/hilo.json'),trayecto_m=sh.LineString(hilo()).length,piezas=result))
 print('Suyda comprobado')
if __name__=='__main__':cotejo(su)
