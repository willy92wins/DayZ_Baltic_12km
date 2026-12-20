from reducir_sur import *
def leer_modelo(data):
 x=od.ODOL.from_bytes(data,strict=True)
 assert not x.lod_errors and len(x.lods)==4
 assert abs(np.array(xyz(x.model_info.bounding_center))).max()<.000003,xyz(x.model_info.bounding_center)
 return x,coords(x)
def caras_t(l,p,tx):
 for se in l.sections:
  if se.texture_index<0 or l.textures[se.texture_index].lower()!=tx:continue
  for i in se.get_face_indices(l.faces):
   a=l.faces[i].vertex_indices
   for u,v in pairwise(a[1:]):yield p[[a[0],u,v]]
def extra(md,ps,org):
 return {nombre:np.array(list(caras_t(md.lods[j],ps[j],tx)))+org for nombre,j,tx in [('vista',0,flow),('agua',3,contacto_agua),('gravaV',0,ff.GRAVEL),('grava',3,ff.BED)]}
def selecciones(md,f,n,ref,sol):
 l=md[0].lods[1];p=md[1][1]
 comp={x.name:x for x in l.named_selections}
 assert len(comp)==f['colisiones']['actual']
 inicio=f['colisiones']['otros']
 dif=0.;solidos=[];maxdesv=0.;tested=0
 for i,(u,ar,top,dd,ix)in enumerate(leer_partes(sol/(n+'.npz')),1):
  sel=comp[f'component{i+inicio:04d}']
  ids=np.array(sel.selected_vertices)
  local=(u-np.array(f['origen'])).astype('f').astype(float)
  m,k=cKDTree(p[ids]).query(local)
  assert len(ids)==len(u)==len(np.unique(k)) and max(m)<.00001
  dif=max(dif,max(m))
  caras=np.array([l.faces[ik].vertex_indices for ik in sel.selected_faces])
  assert len(caras)==len(ar) and set(tuple(sorted(a))for a in caras)==set(tuple(sorted(a))for a in ids[k[ar]])
  # La proyección de la tapa contiene los vértices cubiertos. Una pieza convexa mantiene esa garantía en el interior de cada triángulo.
  pts=p[ids[k]]+f['origen']
  real=pts[ar[top]]
  solidos.append(real-ref.offset)
  org=ref.r[ix]+ref.offset;xx=org.reshape(-1,3)
  # Segunda comprobación, a partir de las caras efectivas leídas del ODOL.
  nor=np.cross(real[:,1]-real[:,0],real[:,2]-real[:,0]);assert np.min(abs(nor[:,1]))>.0000001
  test=np.max(np.sum((xx[:,None,:]-real[None,:,0,:])*(nor/nor[:,1:2])[None,:,:],2),1)
  assert max(test)<.00802,(n,i,max(test))
  maxdesv=max(maxdesv,max(test));tested+=len(ix)
 desv=ref.desvio(np.vstack(solidos))
 assert max(desv)<.000014,(n,max(desv),len(desv),sum(desv>1.))
 return dict(error_lectura=dif,debajo=maxdesv,encima=max(0.,max(desv)),caras_cubiertas=tested)
def contraste(root,base,sol,k,objetos):
 papa=read(base/('obra.json'if k=='saba'else 'fuentes.json'))
 arr=defaultdict(list)
 referencias={}
 for n,t,ref,idx,_ in piezas_sueltas(k,base.name):
  q=objetos[n]
  ori=np.asarray(q['origen'])
  assert sha(root/'project/rail'/n)==q['mlod'] and q['anterior']==code(recurso(q['ruta']))
  raw=(root/'native/output'/n).read_bytes();old=(base/'native/output'/n).read_bytes()
  z,ps=leer_modelo(raw);y,qs=leer_modelo(old)
  for j in (0,2,3):
   a=y.lods[j];b=z.lods[j]
   assert np.array_equal(qs[j],ps[j]),(n,j)
   # La tabla de materiales puede permutar roca y grava al compactar. Resolver el material de CADA cara.
   assert a.textures==b.textures and Counter(m.material_name for m in a.materials)==Counter(m.material_name for m in b.materials)
   assert a.normal_raw==b.normal_raw and a.vertex_raw==b.vertex_raw
   assert len(a.uv_sets)==len(b.uv_sets) and all(np.array_equal(i.uv_data,l.uv_data) for i,l in zip(a.uv_sets,b.uv_sets))
   assert caras_originales(a,qs[j])==caras_originales(b,ps[j])
   # Binarize reordena las caras Roadway al agrupar colisiones. Mantener el índice orientado exacto y el material por polígono.
   def indice(l):
    return Counter((se.texture_index,l.materials[se.material_index].material_name if se.material_index>=0 else '',tuple(l.faces[k].vertex_indices))for se in l.sections for k in se.get_face_indices(l.faces))
   assert indice(a)==indice(b)
  if k!='saba':
   res=extra(z,ps,ori)
   assert material(CursoNom(k)) in [m.material_name for m in z.lods[0].materials]
   assert len(res['vista'])==len(res['agua'])==q['agua'] and len(res['grava'])==len(res['gravaV'])==q['grava']
   for key,tr in res.items():arr[key].append(tr)
  else:
   assert code(old)==q['actual']
   assert sha(base/'salida.npz')==sha(root/'salida.npz')
   # Los volúmenes de los cantos siguen siendo los originales en el conjunto de caras de la geometría.
   g=y.lods[1]
   ii=[a for se in g.named_selections[-37:]for a in se.selected_faces]
   def sign(l,p,z0):return Counter(tuple(sorted(tuple(x)for x in p[list(l.faces[j].vertex_indices)]))for j in z0)
   assert not (sign(g,qs[1],ii)-sign(z.lods[1],ps[1],range(len(z.lods[1].faces))))
  if 'pasarela' in q:
   padre=(D/'via2/native/output'/n).read_bytes();main=recurso(q['ruta'])
   assert code(padre)==q['via2']
   a,r=leer_modelo(padre);b,u=leer_modelo(main);cant=[]
   for j in (0,1,3):
    tablero=caras_originales(a.lods[j],r[j])-caras_originales(b.lods[j],u[j])
    assert len(tablero)>10 and not (tablero-caras_originales(z.lods[j],ps[j])),(j,n)
    cant.append(sum(tablero.values()))
   q['caras_tablero']=cant
  fis=selecciones((z,ps),q,n,ref,sol)
  assert fis['caras_cubiertas']==len(idx)
  q.update(actual=code(raw),compilado_inicial=code(old),caras=[len(v.faces)for v in z.lods],coincidencia=True)
  q['colisiones'].update(lectura=fis,bytes_antes=len(old),bytes=len(raw))
  print(n,len(raw),round(fis['debajo'],6),round(fis['encima'],6),flush=True)
 if k!='saba':return {q:np.vstack(a)for q,a in arr.items()}
class CursoNom:
 def __init__(self,k):self.k=k
def revision(tag,base,sol):
 root=D/tag;d=read(root/'fuentes.json');obj=d['objetos']
 for k in (['saba'] if tag.startswith('saba')else ['Pliussa'] if (root/'Pliussa-fuente.npz').is_file() else [s13,s14]):
  out=contraste(root,D/base,D/sol,k,obj)
  if out:
   a=root/(k+'-lectura.npz')
   if not a.exists():np.savez_compressed(a,**out)
   with np.load(a)as x:assert all(np.array_equal(out[p],x[p])for p in out)
 suma=[q['colisiones'] for q in obj.values()]
 datos={n:sum(u[n]for u in suma)for n in ('antes','actual','caras_antes','caras_despues','bytes_antes','bytes','otros')}
 for label,carp in [('warnings_iniciales',D/base),('warnings',root)]:datos[label]=(carp/'native.log').read_text(encoding='UTF8',errors='ignore').count('PerfWarning: Way too much components')
 assert datos['warnings']==0
 datos.update(maximo=max(x['actual']for x in suma),sobre=max(x['lectura']['encima']for x in suma),bajo=max(x['lectura']['debajo']for x in suma))
 print(datos);save(root/'fisica.json',datos)
 save(root/'obra.json',d)
if __name__=='__main__':revision(*sys.argv[1:])
