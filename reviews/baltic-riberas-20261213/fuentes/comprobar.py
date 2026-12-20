from piezas import *
from auditar import keyid,through,low,terminal,fixes
stage=U/'modelos02'
def compiled():
 repl=[{},{}]
 for item in read(stage/'agua.json'):
  path=stage/'native/output'/Path(item['name']).name
  assert sha(path)==item['compiled']
  for d,t in zip(repl,fromfile(path,np.array(item['pose']))):
   d[int(item['oid'])]=t
 return [Visual(k,d) for k,d in zip(['contacto','vista'],repl)]
def evaluar(db,g,win):
 t=db.local('laminas',*win); b=db.local('lechos',*win)
 return wet(t,g,b,win)
def vecina(old,new):
 return max(range(len(new)),key=lambda i:(new[i].intersection(old).area,-new[i].distance(old)))
def revisar():
 g=np.load(U/'alturas_finales.npy')
 cambio=g0!=g
 assert np.all(g<=g0)
 assert (g0[cambio]>1.025).all()
 np.savez_compressed(U/'cambios.npz',nodo=np.flatnonzero(cambio),antes=g0[cambio],ahora=g[cambio])
 print('nodos',cambio.sum(),(g0-g).max())
 print('protecciones',{k:int(np.sum(cambio&m)) for k,m in fixed.items()})
 info={}
 contact,vista=compiled()
 for p in zones1:
  n=p[0]['n']
  if n not in cases or n==105:continue
  win=bounds(p,96)
  w,s=readw(n)
  old=components(w)
  old_v=components(readw(n,'vista')[0])
  net=[components(evaluar(db,g,win)) for db in (contact,vista)]
  for j,(a,b) in enumerate(pairwise(cases[n])):
   key=keyid(n,j)
   aa,bb=old[a],old[b]
   pa,pb=ops.nearest_points(aa,bb)
   gap=aa.distance(bb)
   q=np.linspace(pa.coords[0],pb.coords[0],int(gap*4)+3); idx=where(*q.T)
   antes=[old_v[vecina(obj,old_v)] for obj in [aa,bb]]
   if key=='VR':
    # The larger visual part on the same reach lies 59 m upstream. Match the two actual tips.
    antes=[min((y for y in old_v if y.intersection(obj).area>.5),key=pt.distance)for pt,obj in zip([pa,pb],[aa,bb])]
   joins=[]
   for layer,parts in enumerate(net):
    src=[aa,bb] if layer==0 else antes
    ii=[vecina(obj,parts) for obj in src]
    joins.append(dict(unida=ii[0]==ii[1],indices=ii,solape=[round(obj.intersection(parts[i]).area,3) for obj,i in zip(src,ii)],distancias=[round(parts[i].distance(pt),3) for i,pt in zip(ii,[pa,pb])]))
   row=dict(id=key,n=n,ini=list(pa.coords[0]),fin=list(pb.coords[0]),metros=round(gap,3),protegido=[k for k,m in fixed.items() if m[idx].any()],previa_visible_separada=not antes[0].equals(antes[1]),contacto=joins[0],visible=joins[1])
   print(key,n,round(gap,2),row['protegido'],row['previa_visible_separada'],*[str(line['indices'])+str(line['distancias']) for line in joins])
   if key not in info:info[key]=row
 save(U/'uniones.json',info)
if __name__=='__main__':revisar()
