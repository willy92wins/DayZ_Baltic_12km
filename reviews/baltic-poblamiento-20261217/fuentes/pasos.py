from cotas import *
from scipy.sparse.csgraph import dijkstra
def malla_pie(loc,li,h,arboles=(),paso=.32,rad=.46,reservas=None):
 # Ocupación por silueta de colisión, huella de tronco y taludes. Cuatro ejes, diagonales sin cortar esquinas.
 x,z,X,Z=V[loc];x-=8;z-=6;X+=6;Z+=5
 nc,nr=math.ceil((X-x)/paso),math.ceil((Z-z)/paso)
 origen=matriz([x,z]);shape=(nr,nc)
 def pix(uv):return (matriz(uv)-origen)/paso
 def mapa(geom):
  a=Image.new('L',(nc,nr));draw=ImageDraw.Draw(a)
  for g in geom:
   if not g.is_empty:
    for ge in sh.get_parts(g):
     ar=pix(sh.get_coordinates(ge))
     if len(ar)>=3:draw.polygon((ar+.5).astype('i').ravel().tolist(),fill=1)
  return np.asarray(a).astype(bool)
 def mundo(filas):return np.stack(np.unravel_index(filas,shape),axis=-1)[...,::-1]*paso+origen
 cosas=[q for q in li if q.loc==loc]
 vigas=[solido(o)if o.uso in ('cerca','verde','reserva','detalle','barca')else o.solido for o in cosas if o.uso!='calle']
 obst=mapa([*vigas,*arboles])
 huellas=mapa([c.libre for c in calles_loc(loc)if c.nom not in ('U-baliza','P-playa')])
 caso=mapa([g for k,g in reservas_vias(loc)if k.startswith('tren')])
 ids=np.arange(nr*nc,dtype='i').reshape(shape)
 y=coords(h,mundo(ids.ravel())).reshape(shape)
 grad=norm(np.stack(np.gradient(y,paso),axis=-1))
 distancia=ndi.distance_transform_edt(~obst)*paso
 puede=(distancia>rad)&(y>1.10)&(grad<.50)&~caso
 coste=1.+1.95*grad+2.*np.clip((1.5-distancia),0.,1.)**2
 conect=[]
 for dz,dx in [(0,1),(1,0),(1,1),(1,-1)]:
  ok=puede&np.roll(puede,(-dz,-dx),axis=(0,1))
  if dx and dz:ok&=np.roll(puede,-dx,axis=1)&np.roll(puede,-dz,axis=0)
  if dz:ok[-1]=0
  if dx==1:ok[:,-1]=0
  if dx==-1:ok[:,0]=0
  r=ids[ok];s=r+dz*nc+dx
  conect.append((r,s,paso*math.hypot(dx,dz)*(coste.ravel()[r]+coste.ravel()[s])*.5))
 aa,bb,cc=[np.concatenate(c)for c in zip(*conect)]
 ww=sparse.csr_matrix((cc,(aa,bb)),shape=(ids.size,ids.size))
 semilla=ids[huellas&puede]
 dd,parent,src=dijkstra(ww,directed=False,indices=semilla,min_only=True,return_predecessors=True)
 out=[];fallos=[]
 for ob in cosas:
  if not ob.permanente:continue
  targets=list(ob.puertas)
  # Los modelos de tienda y granero no tienen LOD Paths. La rampa de Roadway
  # sobrepasa el alero. Contar una boca por pareja de hojas retranqueadas.
  if ob.k=='village_store':targets.append((ob.rel(1.185,-7.59),-ob.es[1]))
  if ob.k=='barn_wood2':targets.extend([(ob.rel(-.19,-13.21),-ob.es[1]),(ob.rel(-.16,12.92),ob.es[1])])
  if ob.futuro:targets=(reservas or {}).get(ob.ref,[(ob.rel(0.,-ob.l/2-.90),-ob.es[1])])
  for i,(pt,n)in enumerate(targets):
   dire=n[::-1]*[1,-1]
   # Boca exterior. Se arranca delante del escalón, sin saltar al otro lado de un muro.
   arr=matriz([pt+n*u+dire*v for u in [0.,.28,.53,.77,1.02,1.26,1.5,1.8]for v in [0.,.32,-.32,.56,-.56]])
   ico=np.rint(pix(arr)).astype(int)
   tr=ids[ico[:,1],ico[:,0]]
   src0=tr[np.isfinite(dd[tr])]
   if not len(src0):
    fallos.append([ob.ref,i,pt,'sin salida']);continue
   id0=int(src0[0]);route=[id0]
   while parent[route[-1]]>=0:route.append(int(parent[route[-1]]))
   path=mundo(np.array(route))
   if len(path)==1:path=np.vstack([path,path])
   ln=sh.LineString(path)
   linea=ln.simplify(.14)
   out.append(dict(id=ob.ref,puerta=i,origen=pt,inicio=float(norm(path[0]-pt)),largo=ln.length,claro=float(np.min(distancia.ravel()[route])),p=sh.get_coordinates(linea),tipo=ob.uso))
 return out,fallos
def analisis_acceso(li,h,arboles=None,paso=.32):
 rutas=[];errores=[]
 for loc in 'MBUP':
  rr,bad=malla_pie(loc,li,h,()if arboles is None else arboles[loc],paso)
  z=sorted(rr,key=lambda d:-d['largo'])
  print(loc,len(rr),'entradas. Máximo',[(u['id'],round(u['largo'],1),round(u['inicio'],2))for u in z[:5]],'fuera',len(bad),[(u[0],u[1]) for u in bad][:10],flush=True)
  rutas+=rr;errores+=bad
 return dict(paso=paso,exteriores=rutas,incidencias=errores)
def rasantes(h):
 out={}
 for r in calles():
  p=lineal(r.linea,.48);v=coords(h,p)
  dif=np.diff(v)/norm(np.diff(p,axis=0))
  out[r.nom]=(float(max(abs(dif))),float(max(abs(np.diff(dif)))),p[np.argmax(abs(dif))])
 return out
if __name__=='__main__':
 h,g=firme()
 print([(n,round(v[0]*100,1),round(v[1]*100,1))for n,v in rasantes(h).items()if v[0]>.04],flush=True)
 salida=analisis_acceso(traer(),h)
 (D0/'caminata.json').write_bytes(enc(salida))
