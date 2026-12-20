from ajuste import *
from reunir import mundo,join
from libro import enc,write
from collections import Counter
import viaje
box=P/'remate'
def proof(l):
 return (l.named_properties,tuple(l.textures),[(s.texture_index,list(s.get_face_indices(l.faces))) for s in l.sections],[tuple(xyz(q))for seq in (l.vertices,l.normals)for q in seq],[q.vertex_indices for q in l.faces],[(s.name,s.selected_faces,s.selected_vertices,s.vertex_weights,s.sections)for s in l.named_selections])
def faces(t):return Counter(tuple(a)for a in t.reshape(-1,9))
def assess(i,old,new,r):
 n=model(i);info=current[str(i)]
 assert code(old)==info['despues'] and new!=old
 x,y=[od.ODOL.from_bytes(t,strict=True)for t in (old,new)]
 assert not y.lod_errors and x.resolutions==y.resolutions
 assert np.array_equal(xyz(x.model_info.bounding_center),xyz(y.model_info.bounding_center))
 a,b=lodblocks(old,x),lodblocks(new,y)
 j=3 if i==bridge else 1
 for k in range(j,len(a)):
  if a[k]!=b[k]:
   assert i in commune and proof(x.lods[k])==proof(y.lods[k]),(i,k)
 u,v=[materialize(t,pose(i),n)for t in (x,y)]
 for k in u:
  if k!='gravaV' or i not in (bridge,edge):assert np.array_equal(u[k],v[k]),(i,k)
 if i==bridge:
  for k in [1,2]:assert faces(tri(x.lods[k],pose(i)))==faces(tri(y.lods[k],pose(i)))
  for t in (x,y):
   assert len(tri(t.lods[0],pose(i)))>8400
  diff=faces(tri(x.lods[0],pose(i)))-faces(tri(y.lods[0],pose(i)))
  assert diff==faces(u['gravaV'])-faces(v['gravaV'])
  delta=np.linalg.norm(v['gravaV']-u['gravaV'],axis=2)
  assert delta.max()<.092 and np.min(u['gravaV'][:,:,1][delta>.0001])>3.105
  r['desplazamiento_compilado_m']=float(delta.max())
 elif i==edge:
  diff=faces(v['gravaV'])-faces(u['gravaV'])
  assert not faces(u['gravaV'])-faces(v['gravaV'])
  ext=np.array(list(diff.elements())).reshape(-1,3,3)
  assert len(ext)==r['pie']['caras']
  # Comprobar la continuidad contra el terreno y la pieza vecina en sus
  # posiciones finales. Las caras nuevas no pueden tocar la lámina de agua.
  import shapely as sh
  river=localT('vista',11408,6766,9)
  tree=sh.STRtree(sh.polygons(river[:,:,::2]))
  assert not tree.query(sh.polygons(ext[:,:,::2]),predicate='intersects').size
  upper=np.unique(ext.reshape(-1,3),axis=0)
  top=np.array([upper[upper[:,0]==x][np.argmax(upper[upper[:,0]==x,2])]for x in np.unique(upper[:,0])])
  lower=np.array([upper[upper[:,0]==x][np.argmin(upper[upper[:,0]==x,2])]for x in np.unique(upper[:,0])])
  d=ground105(lower[:,::2])-lower[:,1]
  assert np.min(d)>.048,np.min(d)
  past=u['gravaV']
  line=np.array([t for t in np.unique(past.reshape(-1,3),axis=0) if t[0]in [11406.44140625,11407.556640625,11409.783203125,11412.5078125]and t[2]<6766.54])
  assert len(line)==4,line
  residual=abs(top[:,1:]-np.array([np.interp(top[:,0],line[:,0],line[:,k])for k in [1,2]]).T)
  assert np.max(residual)<.001
  r['pie'].update(muestras=len(d),error_maximo_m=float(residual.max()),cubierto_compilado_m=float(np.min(d)))
 else:assert faces(tri(x.lods[0],pose(i)))==faces(tri(y.lods[0],pose(i)))
 return dict(info,despues=code(new),caras=len(y.lods[0].faces),bloques_fisicos_sha256=[code(t)for t in b[j:]],solido_binario=lodblocks(data(n),obj(i))[j]==b[j],remate=r)
def prepare():
 details=read(box/'retoque.json');assert len(details)==16
 with ZipFile(archive)as z:
  for tag in ('agua','corriente','mundo'):
   folder=box/tag;dest=folder/'native/output';dest.mkdir(parents=True,exist_ok=True)
   rows=read(H/tag/'datos.json');ins=read(H/tag/'inspeccion.json')
   if tag=='agua':
    for name in ['inspeccion.json','datos.json','comparacion.json',src[0].name]:
     q=folder/name
     if not q.exists():q.hardlink_to(H/tag/name)
     assert q.samefile(H/tag/name)
    continue
   if tag=='mundo':
    masks=read(H/tag/'capas.json');save(folder/'capas.json',masks)
    for n,item in masks.items():
     a=z.read('paa/'+n);assert code(a)==item['despues'];write(dest/Path(n).name,a)
   for key,r in rows.items():
    i=int(key);n=model(i);old=z.read('odol/'+n)
    assert code(old)==current[key]['despues']
    if key in details:
     d=details[key];assert r['mlod']==d['antes']
     new=(box/'native/output'/r['modelo']).read_bytes()
     r['mlod']=d['mlod']
     r['cantos']=r.get('cantos',0)+d.get('cantos',0) if i not in commune else r.get('cantos',0)
     ins[key]=assess(i,old,new,d)
     if i==edge:print(d['pie'],flush=True)
     r['remate']=d
    else:new=old
    write(dest/r['modelo'],new)
   save(folder/'datos.json',rows);save(folder/'inspeccion.json',ins)
   print(tag,len(ins),flush=True)
   if (folder/'comparacion.json').is_file():continue
   if tag=='corriente':
    payload,cert=water(folder,1,{int(k):(lambda i,raw:ins[str(i)]) for k in ins})
    write(folder/src[1].name,payload);save(folder/'comparacion.json',cert)
   else:mundo(folder)
def pack():
 prepare()
 root=box/'agua'
 if not (root/'Baltic-Ribera.json').exists():join(root,box/'corriente',box/'mundo')
 meta=read(root/'Baltic-Ribera.json')
 assert meta['mundo']==base['mundo']and meta['malla']==base['malla']
 assert set(meta['modelos_leidos'])==set(current)
 assert {int(k)for k,v in current.items()if v['despues']!=meta['modelos_leidos'][k]['despues']}==set(ids+commune)
 plan={a['id']:a for a in read(P/'rutaH.json')}
 save(P/'rutaI.json',[plan[k]for k in ['T105','SUYDA','COMUNA']])
 viaje.build('remate/agua','visitaI','rutaI.json')
if __name__=='__main__':pack()
