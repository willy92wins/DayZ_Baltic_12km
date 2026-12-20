from vanos import *
def rehacer_arena(i,root):
 m=ml(i);h=m.lods[0];p=origen(i);assert not len(only('grava',i))
 xyz0=points(h)+p;x,y,z=xyz0.T
 align=suelo1(xyz0[:,::2])-floor(xyz0[:,::2])
 faceidx={k.point_index for f in h.faces if 'gravel'in f.texture or 'stone_tex' in f.texture for k in f.vertices}
 gravel={k.point_index for f in h.faces if 'gravel'in f.texture for k in f.vertices}
 assert not any(k.point_index in faceidx for f in h.faces if 'normalmap'in f.texture for k in f.vertices)
 # Son las pieles de grava del lecho anterior. Cada vertex conserva la distancia a su apoyo real.
 q=xyz0.copy();q[list(faceidx),1]+=align[list(faceidx)]
 # Desvanecer elevación extrínseca en la zona de transición más próxima al agua.
 delta=y-floor(xyz0[:,::2])
 a=fade((abs(align)-.008)/.075)
 q[list(faceidx),1]-=.033*a[list(faceidx)]
 for j in faceidx:h.points[j].coords=tuple(q[j]-p)
 ids=np.array(sorted(gravel))
 if not np.any(abs(align[ids])>.001):return
 norms=defaultdict(list)
 for f in h.faces:
  if 'gravel' not in f.texture:continue
  t=q[[k.point_index for k in f.vertices]]
  n=normal(np.cross(t[1]-t[0],t[2]-t[0]))
  for k in f.vertices:
   j=k.normal_index;norms[j].append(n if n@h.facenormals[j]>=0 else -n)
 for j,arr in norms.items():
  n=normal(np.sum(arr,axis=0))
  if n@n>.998:h.facenormals[j]=tuple(n)
 gr=totria(h,[f for f in h.faces if 'gravel'in f.texture])+p
 v=gr.mean(1);pt=v[:,::2];d=v[:,1]-suelo1(pt)
 before=np.max(y[ids]-suelo1(xyz0[ids,::2]))
 # Los límites exteriores deben acabar enterrados incluso en una diagonal de celda de 6 m.
 corners=Counter(tuple(sorted((u.point_index,w.point_index)))for f in h.faces if 'gravel'in f.texture for u,w in zip(f.vertices,f.vertices[1:]+f.vertices[:1]))
 ed=np.array([k for k,v in corners.items()if v==1])
 if len(ed):
  ids=np.unique(ed.ravel())
  b=q[ids,1]-suelo1(q[ids][:,::2])
  take=ids[(b>-.015)&(abs(align[ids])>.002)]
  q[take,1]=suelo1(q[take][:,::2])-.032
  for k in take:h.points[k].coords=tuple(q[k]-p)
  print(i,'baño',len(take),len(ids))
 setbounds(h,centro(i))
 print(i,len(faceidx),round(float(before),3),round(float(np.max(d)),3))
 return save_model(root,i,m,perfil_corregido=len(faceidx),antes_max=float(before),despues_max=float(d.max()))
def run(root):
 pasoT();preparo(root);out={}
 for i in [16822626,16822583,16818731,16818683,16823924,16824012]:
  row=rehacer_arena(i,root)
  if row:out[i]=row
 finish(root,out)
if __name__=='__main__':run(D/sys.argv[1])
