from puntos_foto import *
def detail(k,rays,all0=False):
 f=next(q['frames'][0]for q in read(O/'Baltic-Recorrido-Fotos/indice.json')['items'] if q['id']==k)
 t,ids=prepare(f)
 if all0:
  extra=[];extraids=[]
  x,_,z=f['feet']
  sub=tab[np.hypot(tab['matrix'][:,9]-x,tab['matrix'][:,11]-z)<80]
  for a in sub:
   i=int(a['ids']);p=names[a['model']]
   if p.startswith('dz/')or i in abs(ids)or 'stream' in p or 'water' in p:continue
   n=triangles(i,odol(i).lods[0],lambda q:True)
   if len(n):extra.append(n);extraids.extend([i]*len(n))
  if extra:
   t=np.concatenate([t]+extra);ids=np.r_[ids,extraids]
 print(k)
 out=[]
 for x,y in rays:
  d=[cast(f,x,y,lens,t,ids)for lens in [843,895,951]]
  p=d[0] if k=='VR1' else d[1]
  if p[0] is not None:
   i,u,h,v=p
   el=float(alturas(np.array(u),np.array(v)))
   print(x,y,[r[0]for r in d],p[1:],round(h-el,3))
  else: print(x,y,[r[0]for r in d])
  out.append([x,y,d])
 return out
if __name__=='__main__':
 q=detail('VR2',[(x,y)for y in [225,375,455,530]for x in [1339,1364,1386,1421]]+[(293,61),(660,61),(844,397)],True)
 p=detail('VR1',[(x,y)for y in [585,607,622]for x in [1444,1465,1486,1501,1530]],True)
 save(D/'proyeccion.json',dict(VR1=p,VR2=q))
