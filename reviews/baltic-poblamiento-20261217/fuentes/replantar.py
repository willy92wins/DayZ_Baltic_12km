from pasos import *
# Un árbol no puede pasar por una fachada aunque el centro del tronco quede fuera.
def radios(esp,c):
 sc=c
 z=esp['tipo'];t=esp['radio']*sc;v=esp['radioV']*sc;r=esp['copa']*sc
 fis=max(.24,t)
 ruta=max(.36,t,.72*v if z in ('tronco','matorral','carrizo')else .42*v)
 arbol=.56*r if z in ('conifera','frondosa')else min(fis,1.3)
 return np.array([max(1.015*r,t,v*.94),max(t,v*.65),fis,ruta,arbol,max(.15,.83*r),min(max(.30,fis*.78),1.4)])
def raiz_geo(p,esp,sc):
 fis=radios(esp,sc)[2]
 return sh.Point(p).buffer(fis)
def acceso_rec(loc,li,rutas):
 ids={q.ref for q in li if q.loc==loc}
 return [sh.LineString(q['p']).buffer(.66)for q in rutas if q['id']in ids]
def zonas(loc,li,rutas):
 res=[[],[],[],[],[],[]]
 for q in li:
  if q.loc!=loc:continue
  if q.futuro:res[0].append(q.huella.buffer(1.35));continue
  if q.permanente:res[0].append(q.huella.buffer(.42));res[1].extend(q.pasillos)
  elif q.uso=='verde':res[4].append(q.huella.buffer(q.radio*.38))
  elif q.uso=='cerca':res[2].append(q.huella.buffer(.08))
  elif q.k.startswith(('lamp_','power_pole')):res[0].append(q.huella)
  elif q.uso in ('detalle','calle','carga','barca'):res[1].append(q.huella.buffer(.36))
  else:raise ValueError(q.uso)
 dominio=sh.box(*V[loc]).buffer(14.)
 for n,p in reservas_vias(loc):
  if n.startswith(('tren','carreteras','pistas','caminos','orilla','llegadas')):
   p=p.intersection(dominio)
  if not p.is_empty:res[3].append(p.buffer(.12))
 res[3].extend(acceso_rec(loc,li,rutas))
 for pa,_ in patios(loc):res[2].append(pa.buffer(-.85))
 # Los rellanos del aserradero son de carga y descarga.
 if loc=='P':
  res[2].extend([rect([3181,8791],-3.,38,63),rect([3183.,8758.],-5.,32.,24.)])
 # Distinguir las importaciones existentes en los accesos del resto de la costa.
 res[5].extend(q.huella.buffer(.45)for q in li if q.loc==loc and q.uso=='reserva')
 return [x for x in res]
class Proximidad:
 def __init__(self,geos):
  self.arb=[sh.STRtree([g for g in gg if not g.is_empty])for gg in geos]
 def distancias(self,xy):
  xy=np.atleast_2d(xy);puntos=sh.points(xy)
  result=np.full((len(xy),len(self.arb)),1e4)
  for j,ar in enumerate(self.arb):
   if len(ar):
    ix,d=ar.query_nearest(puntos,return_distance=True,all_matches=False,max_distance=16.)
    result[ix[0],j]=d
  return result
def calidades(q):
 mm=masks()
 x,z=q[:,0],q[:,1]
 j=np.round(x/6).astype(int);i=2047-np.round(z/6).astype(int)
 def l(k):return mm[k][i,j]
 agua=(l('zonasv_agua')|l('litoral_wet')|l('situacion_agua')|l('situacion_navegable'))
 hum=l('hum')
 prote=l('situacion_apoyos')|l('situacion_reserva')|l('zonasv_orillas')|l('zonasv_respeto')
 return (agua.astype('i')+hum.astype('i')*2+prote.astype('i')*4)
def bases(k):
 r=pl(k)
 i=r['veg'];ob=r['o'][i];pie=r['raiz'][i];ix=r['indice'][i]
 es=[flora()[m]for m in ob['model']]
 sc=norm(ob['matrix'][:,3:6])
 rad=np.array([radios(e,s)for e,s in zip(es,sc)])
 return ob,pie,ix,es,sc,rad
@lru_cache(1)
def apoyos_activos():return proteccion()[1]
def plantas(k,li,h,rutas):
 locs=['U','P']if k=='U'else [k]
 ob,base,indices,es,esc,rad=bases(k);origen=xz(base)
 # Retranqueo con respecto a la calle, piezas, copas y aperturas de las puertas.
 grupos=[[]for _ in range(6)]
 for loc in locs:
  for out,ins in zip(grupos,zonas(loc,li,rutas)):out.extend(ins)
 dist=Proximidad(grupos)
 paso=sh.union_all([sh.box(*V[c]).buffer(37.)for c in locs])
 cerca=sh.intersects(sh.points(origen),paso)
 visible=np.flatnonzero(cerca)
 libre=dist.distancias(origen[visible])-rad[visible,:6]
 mov=visible[np.any(libre<0.,axis=1)]
 misma=calidades(origen)
 # Se evita desplazar un carrizo sobre la banda de costa si solo roza el camino con una hoja.
 fijas=np.zeros(len(ob),bool)
 fijas[visible]=np.array([es[i]['tipo']=='carrizo'for i in visible])&(libre[:,3]<0.)&(libre[:,[0,1,2,4,5]].min(1)>.01)
 mov=mov[~fijas[mov]]
 print(k,'ventana',len(visible),'afectados',len(mov),Counter(es[i]['tipo']for i in mov),'franjas',Counter(misma[mov]),'cañas',int(fijas.sum()),flush=True)
 fin=origen.copy()
 en_obras=np.zeros(len(ob),bool);en_obras[mov]=True
 dic=defaultdict(list)
 def clavepp(p):return tuple(map(int,p//6.))
 for i,p in enumerate(fin):
  if not en_obras[i]:dic[clavepp(p)].append(i)
 def colision(pt,a,m):
  u,v=clavepp(pt)
  for x in range(u-1,u+2):
   for z in range(v-1,v+2):
    for j in dic.get((x,z),()):
     if abs(fin[j,0]-pt[0])>5.5 or abs(fin[j,1]-pt[1])>5.5:continue
     rr=max((rad[j,6]+rad[a,6])*.82,.64 if m else 1.02)
     if not m and es[j]['tipo']in ('frondosa','conifera'):rr=max(rr,min(4.5,.57*(rad[a,4]+rad[j,4])))
     if np.sum((fin[j]-pt)**2)<rr**2:return True
  return False
 prioridad=sorted(mov,key=lambda i:(-misma[i],-rad[i,:6].max(),int(ob['ids'][i])))
 # Candidatos deterministas de radio creciente. Se prefiere cota próxima y la misma categoría de humedad.
 fallido=[]
 rng=np.random.default_rng(921224+ord(k))
 paso_bloq=Proximidad([[g for loc in locs for _,g in reservas_vias(loc)]+[p for n,p in apoyos_activos()if n.startswith(WORLD)]])
 x0,z0,x1,z1=STUDY[k]
 for i in prioridad:
  m=es[i]['tipo'] in ('matorral','carrizo','tronco')
  orig=origen[i];ci=misma[i]
  for a,b,n in [(1.2,12.,58),(10.,26.,75),(22.,41.,101),(38.,65.,115),(58.,102.,160),(95.,156.,320)]:
   t=np.arange(n)*2.39996323+rng.uniform(-np.pi,np.pi)
   d=np.sqrt(np.linspace(a*a,b*b,n))
   pts=orig+np.stack([np.cos(t),np.sin(t)],1)*d[:,None]
   pts=pts[(pts[:,0]>x0+20)&(pts[:,0]<x1-20)&(pts[:,1]>z0+20)&(pts[:,1]<z1-20)]
   if len(pts)==0:continue
   ok=(calidades(pts)==ci)&(coords(h,pts)> (1.55 if ci==0 else .92))
   pts=pts[ok]
   if len(pts)==0:continue
   d=paso_bloq.distancias(pts)[:,0]
   pts=pts[d>=max(.18,rad[i,3])]
   if not len(pts):continue
   dif=dist.distancias(pts)-rad[i,:6]
   pts=pts[np.all(dif>=.1,axis=1)]
   if not len(pts):continue
   # No saltar ningún canal. En una península, una distancia corta en planta puede atravesar el agua.
   vec=pts-orig
   dy=abs(coords(h,pts)-base[i,1])
   zt=coords(h,pts[:,None,:]+matriz([[-1,-1],[1,-1],[1,1],[-1,1]])*max(.7,min(4.,rad[i,6])))
   coste=norm(vec)+dy*3.+np.ptp(zt,axis=1)*4.0+rng.random(len(pts))*min(8,b*.26)
   elegido=None
   for idx in np.argsort(coste):
    p=pts[idx]
    if colision(p,i,m):continue
    if np.min(coords(h,np.linspace(orig,p,1+max(2,math.ceil(norm(p-orig)/2.)))))<=.85:continue
    if np.ptp(zt[idx])>1.3:continue
    elegido=p;break
   if elegido is None:continue
   fin[i]=elegido;dic[clavepp(fin[i])].append(i)
   break
  else:fallido.append(i)
 if fallido:
  print(k,'sin destino',[(int(ob['ids'][i]),np.round(origen[i],1).tolist(),int(misma[i]),es[i]['tipo'])for i in fallido[:16]],flush=True)
 assert not fallido,(k,len(fallido))
 # Se conserva cada pose y la diferencia de apoyo original. Al trasladar, se corrige el residuo del pivote.
 dh=coords(h,fin)-suelo(origen)
 ix=np.flatnonzero(en_obras|(np.abs(dh)>.0005))
 mod=ob[ix].copy()
 change=fin[ix]-origen[ix]
 mod['matrix'][:,9]+=change[:,0]
 mod['matrix'][:,11]+=change[:,1]
 mod['matrix'][:,10]+=dh[ix]-np.where(en_obras[ix],base[ix,1]-suelo(origen[ix]),0.)
 fix=pies(mod)
 assert np.max(norm(xz(fix)-fin[ix]))<.002
 maximo=norm(change)
 print(k,'en suelos nuevos',len(ix)-len(mov),'distancia m',np.percentile(maximo[maximo>0],[0,50,95,100]).round(2),flush=True)
 assert np.array_equal(calidades(fin[mov]),misma[mov])
 return dict(keys=indices[ix],antes=ob[ix],despues=mod,traslado=en_obras[ix],ant=base[ix],fin=fix)
def xplantas():
 h,g=firme()
 li=traer()
 datos=analisis_acceso(li,h)
 assert not datos['incidencias']
 (D0/'caminata.json').write_bytes(enc(datos))
 for k in 'MBU':
  data=plantas(k,li,h,datos['exteriores'])
  np.savez(D0/('traslado'+k+'.npz'),**data)
def finales(k):
 ob,base,indices,es,esc,rad=bases(k)
 patch=dict(np.load(D0/('traslado'+k+'.npz')))
 i=np.searchsorted(indices,patch['keys'])
 assert np.array_equal(ob[i],patch['antes'])and np.array_equal(indices[i],patch['keys'])
 ob[i]=patch['despues'];base[i]=patch['fin']
 return ob,base,indices,es,esc,rad
def obstaculos():
 arbs={}
 for k in 'MBU':
  ob,base,indices,es,esc,rad=finales(k)
  for loc in ('UP'if k=='U'else k):
   ix=np.flatnonzero(sh.intersects(sh.box(*V[loc]).buffer(14.),sh.points(xz(base))))
   arbs[loc]=[sh.Point(xz(base[i])).buffer(rad[i,2])for i in ix]
 return arbs
if __name__=='__main__':xplantas()
