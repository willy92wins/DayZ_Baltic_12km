from replantar import *
from calzada import alineacion,CURSOS
from catalogo import caras as indices_malla
@lru_cache(None)
def original(m):
 especie=flora()[m]
 path=DZ.parent/especie['modelo']
 assert sha(path)==especie['sha']
 data=od.ODOL.from_bytes(path.read_bytes(),strict=True)
 lod=data.lods[0]
 assert lod.resolution<1e6
 return vertices(lod,[0,0,0]),np.array(list(indices_malla(lod)))
def radios_altura(m,y):
 v,f=original(m);v=v+matriz(flora()[m]['centro'])
 fn=v[f][:,:,1]
 flag=(fn.max(1)>=.28)&(fn.min(1)<=y)
 return norm(xz(v[f[flag]])).max(initial=0.)
def medir(e,h,y=3.45):
 v,f=original(int(e['model']))
 p=e['matrix'].astype(float)
 todos=v@p[:9].reshape(3,3)+p[9:]
 ys=todos[:,1]-coords(h,xz(todos))
 vals=ys[f]
 ff=(vals.max(1)>=.26)&(vals.min(1)<=y)
 if not np.any(ff):return sh.Point()
 arr=todos[np.unique(f[ff])]
 return sh.convex_hull(sh.multipoints(xz(arr)))
def bandas(locs):
 for q in calles():
  if q.loc not in locs:continue
  if q.nom not in {n for n,_,_ in CURSOS}:continue
  line=alineacion(q.xy if q.nom!='P-giro'else [*q.xy[:2],(3188.4,8754.8),(3194.,8754.6),(3197.9,8757.)])
  ancho=q.ancho*.5
  yield q.nom,line,ancho
def detectar(k,h):
 locs='UP'if k=='U'else k
 ob,pie,ix,es,sc,rad=finales(k)
 calles0=list(bandas(locs))
 geos=Proximidad([[l]for n,l,d in calles0])
 d=geos.distancias(xz(pie))
 hay=np.flatnonzero(np.min(d,axis=1)<rad[:,0]+4.3)
 dictamen={}
 for i in hay:
  mold=medir(ob[i],h)
  if mold.is_empty:continue
  for j,(n,l,r)in enumerate(calles0):
   if d[i,j]>rad[i,0]+4.3:continue
   real=float(mold.distance(l))
   if real<r-.03:
    dictamen.setdefault(int(ix[i]),[]).append(dict(ref=n,id=int(ob['ids'][i]),nombre=Path(es[i]['modelo']).stem,xz=xz(pie[i]),radio=rad[i,0],profundidad=r-real,distancia_eje=d[i,j],libre=real))
 return dictamen
def revision(tag):
 h,g=firme();sal={}
 for k in 'MBU':
  inc=detectar(k,h)
  print(k,len(inc),'eje',len([i for i,ls in inc.items()if any(z['libre']<1.6 for z in ls)]),flush=True)
  for i,ls in sorted(inc.items(),key=lambda z:-max(q['profundidad']for q in z[1]))[:10]:
   z=ls[0];print(i,z['nombre'],z['ref'],np.round(z['xz'],1),round(z['libre'],2))
  sal[k]=inc
 (D0/('ramas'+tag+'.json')).write_bytes(enc(sal))
if __name__=='__main__':revision(sys.argv[1])
