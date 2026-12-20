from sotos import *
def suyd(m,p):
 # El cajón del puente es independiente. Comprimir solo el ribazo de grava y los cantos
 # con la misma transformación afín de sus LOD físicos y visuales.
 for h in m.lods:
  if 9e14<h.resolution<1.1e15:continue
  a=points(h)+p
  if 9e12<h.resolution<1.1e13:
   ind={v:k for k,v in enumerate(h.points)}
   k=[]
   for sel in h.selections.values():
    ix=[ind[v]for v in sel.points]
    if not ix:continue
    if np.max(a[ix,1])<3.54:k+=ix
   j=np.unique(k)
  else:
   k=[v.point_index for f in h.faces if ('gravel'in f.texture or 'stone_tex' in f.texture) and all(a[b.point_index,1]<3.57 for b in f.vertices) for v in f.vertices]
   j=np.unique(k)
  assert len(j)>450,(h.resolution,len(j))
  b=a[j,1];a[j,1]=3.055+.525*(b-3.10)-.0025*(a[j,0]-8431.)
  for v in j:h.points[v].coords=tuple(a[v]-p)
  print('Suyda',h.resolution,len(j))
def hacer(root):
 i=19400239;m=ml(i);p=origen(i)
 preparo(root);suyd(m,p)
 h=m.lods[0]
 for f in h.faces:
  if 'gravel'not in f.texture or any(h.points[k.point_index].coords[1]+p[1]>3.6 for k in f.vertices):continue
  # Proyección oblicua para que el detalle de grava continúe en ambos lados del reborde.
  for k in f.vertices:
   x,y,z=h.points[k.point_index].coords
   k.uv=(.304*x+.058*z-.122*y,-.304*z+.058*x-.241*y)
 s=save_model(root,i,m,cauce='Suyda')
 finish(root,{i:s})
 a=original(i);b=objnew(i,s|dict(serie=root.name))
 def ident(t):return sorted(tuple(x)for x in t.reshape(len(t),9))
 assert ident(a['rail'])==ident(b['rail'])
 t=only('grava',i)
 t[:,:,1]=3.055+.525*(t[:,:,1]-3.10)-.0025*(t[:,:,0]-8431.)
 err=np.max(np.abs(np.array(ident(t))-np.array(ident(b['grava']))))
 print('error ordenado',err)
 for tag,x in [('viejo',a['grava']),('nuevo',b['grava'])]:
  vals=[]
  for x0 in np.arange(8422,8436,.16):
   z=np.arange(7550,7570,.12);q=np.c_[np.full(len(z),x0),z];v=lamina(localT('vista',8430,7560,30),q);g=lamina(x,q)
   q1=lamina(localT('agua',8430,7560,30),q)
   wet=(q1>np.maximum(g,floor(q))+.015)
   vals.append(float(wet.sum()*.12))
  print(tag,round(min(vals),2),round(np.mean(vals),2))
 print('vía idéntica',len(a['rail']))
if __name__=='__main__':hacer(D/sys.argv[1])
