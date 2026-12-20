from aporte import *
from tallerX import bajas
def triangulos(l,i):
 p=pose(i)
 q=np.array([xyz(v)for v in l.vertices])@p[:3]+p[3]
 return selector(l,q)
def codigo(t):
 a=t.astype('<f4')
 return collections.Counter(np.roll(f,-int(np.lexsort(f.T)[0]),axis=0).tobytes()for f in a)
def verifica(i,out=XROOT):
 fila=read(out/f'reglas/{i}.json')
 r=out/'native/output'/Path(fila['modelo']).name
 assert sha(out/'project/tramos'/r.name)==fila['mlod']
 assert code(data(model(i)))==fila['antes']
 a=odol(i);b=od.ODOL.from_bytes(r.read_bytes(),strict=True)
 assert not b.lod_errors and len(b.lods)==len(a.lods)==4
 for key in ('bounding_center','shadow_offset'):
  u,v=getattr(a.model_info,key),getattr(b.model_info,key)
  if key=='shadow_offset':assert struct.pack('<f',u)==struct.pack('<f',v)
  else:assert np.array_equal(xyz(u),xyz(v)),(i,key)
 for k in ('min_shadow','prefer_shadow_volume','preferred_shadow_buffer_lod','preferred_shadow_buffer_lod_vis','preferred_shadow_volume_lod'):
  assert getattr(a.model_info,k)==getattr(b.model_info,k)
 for j,(s,t)in enumerate(zip(a.lods[1:],b.lods[1:]),start=1):
  assert np.array_equal([xyz(q)for q in s.vertices],[xyz(q)for q in t.vertices]),(i,j)
  assert [f.vertex_indices for f in s.faces]==[f.vertex_indices for f in t.faces]
  assert t.textures==s.textures and [m.material_name for m in s.materials]==[m.material_name for m in t.materials]
  assert [(l.name,tuple(l.selected_vertices),tuple(l.selected_faces))for l in s.named_selections]==[(l.name,tuple(l.selected_vertices),tuple(l.selected_faces))for l in t.named_selections]
 assert len(b.lods[0].faces)==fila['caras']
 old,typ=triangulos(a.lods[0],i);now,new=triangulos(b.lods[0],i)
 for tag in [1,8]:
  assert codigo(old[typ==tag])==codigo(now[new==tag]),(i,tag)
 antes=codigo(old[(typ!=1)&(typ!=8)])
 despues=codigo(now[(new!=1)&(new!=8)])
 assert not (antes-despues),(i,'caras antiguas perdidas',sum((antes-despues).values()))
 extra=despues-antes
 tall=np.array([np.frombuffer(k,'<f4').reshape(3,3)for k in extra.elements()]).reshape(-1,3,3)
 assert len(tall)==sum(q['caras']for q in fila['marcas'].values()),i
 if len(tall):
  length=tall[:,1:]-tall[:,0:1]
  assert np.min(np.linalg.norm(np.cross(length[:,0],length[:,1]),axis=1))>.003
  assert mask.replace('/','\\').encode()in r.read_bytes().lower()
 print(i,'geom, contacto, agua, aporte',len(b.lods[1].faces),len(b.lods[3].faces),int((typ==1).sum()),len(tall),flush=True)
 fila.update(despues=sha(r),agua=int((typ==1).sum()),apoyo=len(b.lods[3].faces),colision=len(b.lods[1].faces),memoria=len(b.lods[2].vertices),aporte=len(tall),sombra_igual=True,agua_identica=True,caras_previas_conservadas=True)
 return fila,tall
def control(n,tris):
 ix,tag,step,pts=parches[n]
 # Muestreo independiente del archivo compilado. Todas las piezas limítrofes
 # participan en las coberturas visuales y físicas. No se toma la máscara del autor como referencia.
 center=np.array([a[:2]for a in pts]).mean(0)
 x,z=center+[.003169,.002333]
 L=max(np.max(abs(np.array(a[:2])-center))+max(a[2:4]) for a in pts)*2+1.47
 T=tris[clip(tris,x,z,L/2)]
 d=mesa(x,z,L,2*int(np.ceil(L/.033))+1)
 H=raster(T,x,z,d['st'],d['n'])
 full=np.maximum(d['h'],H)
 delta=full-d['h'];mod=delta>.00016
 assert mod.any()
 wet0=d['w']>d['h'];wet1=d['w']>full
 change=np.sum(wet0!=wet1)
 print(n,'delta mm',round(float(delta.max())*1e3,2),'costa',int(change),'área m²',round(mod.sum()*d['st']**2,3),'fondo',round((mod&wet1).sum()*d['st']**2,2),flush=True)
 assert delta.max()<.0245 and not change,n
 assert not np.any((full[mod]-d['road'][mod])>np.maximum(.0245,(d['h'][mod]-d['road'][mod])+.0001)),n
 record=dict(muestras=H.size,resolucion_m=d['st'],max_mm=float(delta.max()*1000),zona_m2=float(mod.sum()*d['st']**2),cambios_orilla=int(change),sumergido_m2=float((mod&wet1).sum()*d['st']**2))
 if n=='Entrante':
  pocket=((d['X']-5874.13)/.415)**2+((d['Z']-1237.26)/.725)**2<1.
  visible=(d['g']>d['terra']+.001)
  after=(np.maximum(d['g'],H)>d['terra']+.001)
  record.update(suelo_visible_antes_m2=float((pocket&~visible).sum()*d['st']**2),suelo_visible_despues_m2=float((pocket&~after).sum()*d['st']**2))
  print('En el hueco, m²',record['suelo_visible_antes_m2'],record['suelo_visible_despues_m2'])
  assert record['suelo_visible_despues_m2']<.01 and record['suelo_visible_antes_m2']>.65
 return record
def run(root=XROOT):
 m={};sectores={}
 for i in sorted(set(focos)|set(bajas)):
  q,tris=verifica(i,root)
  m[str(i)]=q
  for n in focos.get(i,[]):sectores[n]=control(n,tris)
  gc.collect()
 save(root/'piezas.json',m);save(root/'margenes.json',sectores)
if __name__=='__main__':run()
