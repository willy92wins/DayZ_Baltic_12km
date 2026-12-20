"""Desviar copas de cubiertas y fustes de pasos. Conservar el ejemplar y su apoyo a tierra."""
from lote_k import *
from shapely.affinity import translate
def limites_verdes(o):
 p=arbolado()[o['modelo']]
 a=p['tipo']
 mod,gen=lod_verde(o['nombre'])
 assert gen==p['sha']
 h=[]
 for v in mod:
  if len(v)<3:
   h.append(sh.Point(o['raiz']).buffer(max(.15,o['radio'])));continue
  q=movil(v,o['m'])[:,::2]
  zona=sh.MultiPoint(q).convex_hull
  h.append(zona.simplify(.021))
 return h,a
@lru_cache(None)
def lod_verde(name):
 odol,h=leer(name)
 out=[]
 for l in (odol.lods[0],nearlod(odol,1e13)):
  q=vertices(l,np.zeros(3)) if l is not None else []
  if len(q)>40:
   cv=ConvexHull(q,qhull_options='QJ')
   q=q[cv.vertices]
  out.append(q)
 return out,h
def rayas():
 vis=[sh.LineString(senda()).buffer(1.686)]
 for k,a in ramales().items():
  for pts,w in a:
   q=calle(ADIC[k],pts)if k in ADIC else pts
   vis.append(sh.LineString(q).buffer(.773*w))
 return sh.union_all(vis)
def contornos(obra):
 zonas={k:sh.from_wkb(v)for k,v in obra['zonas'].items()}
 obra_central=[zonas[k+'_vis'].buffer(.56)for k in KM]
 obra_central.extend([suelo_k('K01',-12.61,12.61,-6.76,6.74),suelo_k('K01',-3.24,3.24,-8.46,-5.8),suelo_k('K02',-12.67,12.67,-6.71,5.25),suelo_k('K02',-11.24,-4.21,4.2,8.35)])
 puertas=[];rutas=[rayas()]
 for a in obra['plan']:
  u=sh.from_wkb(a['vis'])
  tipo=next(q['uso']for q in obra['nuevos']if q['ref']==a['ref'])
  if tipo in ('comercio','vivienda','taller','servicio') or a['modelo'].startswith(('shed_','misc_greenhouse')):
   obra_central.append(u.buffer(.31))
  puertas.append(sh.from_wkb(a['puertas']))
 for k in ('K03','K04'):
  puertas.append(zonas[k+'_vis'].buffer(.217))
  rutas.append(zonas[k+'_paso'].buffer(.17))
 # Tránsito exterior de ambos extremos de nave y del acceso de servicio.
 for k,pts,w in [('K01',[[-18.5,0],[-13.,0]],2.16),('K01',[[0,8.],[-.2,12.05],[-1.88,14.18]],2.176),
                 ('K01',[[2.1,11.44],[8.46,9.13],[13.7,5.2],[15.,.26],[14.93,-6.62]],1.27),
                 ('K02',[[0.,6.5],[0.,12.11]],2.07),('K02',[[-25.93,.0],[-13.,.0]],2.27),('K02',[[13.,0],[26.78,0]],2.21),
                 ('K02',[[-27.17,8.79],[-22.,11.25],[0,11.07],[22,10.43],[26.73,9.17]],1.8)]:
  rutas.append(sh.LineString(calle(k,pts)).buffer(w))
 return tuple(sh.union_all(q,grid_size=.003)for q in (obra_central,puertas,rutas))
def cargar_verde(lim):
 vest={};a=lim.bounds;um=lim.buffer(67.)
 sh.prepare(um)
 for o in recorte():
  if not o['flora']:continue
  p=o['raiz']
  if not sh.contains_xy(um,*p):continue
  (v,g),tipo=limites_verdes(o)
  vest[o['id']]=dict(base=o,vista=v,geo=g,p=p,tipo=tipo)
 print('Flora localizada',len(vest),lod_verde.cache_info(),flush=True)
 return vest
def conflictos(g,jard,accesos,marcha):
 sh.prepare(jard);sh.prepare(accesos);sh.prepare(marcha)
 razones={}
 for i,o in g.items():
  v=o['vista'];q=o['geo'];motivos=[]
  arbol=o['tipo']in ('conifera','frondosa')
  if sh.dwithin(jard,v,.23)or sh.dwithin(jard,q,.39):motivos.append('edificación')
  if sh.dwithin(accesos,q,.18) or (not arbol and sh.dwithin(accesos,v,.123)):motivos.append('anexos y entradas')
  if sh.dwithin(marcha,q,.22)or(not arbol and sh.dwithin(marcha,v,.14)):motivos.append('tránsito')
  if motivos:razones[i]=motivos
 return razones
def colocacion(root):
 obra=read(root/'obra.json')
 jard,accesos,marcha=contornos(obra)
 lim=sh.union_all([jard,accesos,marcha])
 g=cargar_verde(lim)
 razon=conflictos(g,jard,accesos,marcha)
 print(len(razon),'afectados',collections.Counter(g[i]['tipo']for i in razon))
 resto={i:r for i,r in g.items()if i not in razon}
 net=sh.union_all([huella('pavement').buffer(1.0),huella().buffer(1.13),ejes_de_calle().buffer(1.96)])
 no=sh.union_all([lim.buffer(.34),net],grid_size=.002)
 for geo in [no,jard,lim,net]:sh.prepare(geo)
 cambios=[]
 orillas=hb.terreno
 for i in sorted(razon,key=lambda i:(-g[i]['base']['copa'],i)):
  o=g[i];ori=o['p'];cl=orillas(ori);mt=o['base']['m']
  if cl&1 or cl&4:raise ValueError(('ejemplar protegido',i,ori,cl))
  madera=o['tipo']=='tronco'
  arbol=o['tipo']in ('conifera','frondosa')
  centro=np.array([q['p']for q in resto.values()])
  ind=cKDTree(centro)
  obst=sh.STRtree([q['geo'] for q in resto.values()])
  z0=cota(ori)
  destino=None
  for a,b,n in [(1.52,10.,104),(7.,18.,176),(14.,32.,367),(29.,49.,808),(45.,60.,1081)]:
   t=np.arange(n)*2.39996323+i*.382
   d=np.sqrt(np.linspace(a*a,b*b,n))
   p=ori+np.stack([np.cos(t),np.sin(t)],1)*d[:,None]
   pts=p[(orillas(p)==cl)&(cota(p)>1.16)&(abs(cota(p)-z0)<1.33)]
   if len(pts)==0:continue
   pasos=ori[None,None,:]+(pts[:,None,:]-ori[None,None,:])*np.linspace(0,1,16)[None,:,None]
   aguas=orillas(pasos.reshape(-1,2)).reshape(len(pts),-1)
   idx=((aguas&5)==0).all(axis=1)&(ind.query(pts)[0]> (1.96 if arbol else 1.08))&(~sh.contains_xy(no,pts[:,0],pts[:,1]))
   pts=pts[idx]
   if len(pts)==0:continue
   test=sh.get_coordinates(o['geo'])-ori
   dif=cota(pts[:,None,:]+test[None,:,:])-cota(pts)[:,None]
   antes=cota(test+ori)-z0
   error=np.max(abs(dif-antes),1)
   metrica=np.linalg.norm(pts-ori,axis=1)+np.abs(cota(pts)-z0)*1.9+error*(19 if madera else 7)-np.minimum(ind.query(pts)[0],4)*.84
   for idx in np.argsort(metrica):
    p=pts[idx];u=p-ori
    if madera and error[idx]>.196:continue
    # La densidad original y la del testigo difieren en 36941. Respetar su cupo de vegetación.
    candidato=mt.copy()
    candidato[9::2]=np.float32(candidato[9::2]+u)
    if (ens.tile(mt)==36941)!=(ens.tile(candidato)==36941):continue
    q=translate(o['geo'],*u)
    if sh.intersects(no,q)or len(obst.query(q,predicate='dwithin',distance=.46 if arbol else .174)):continue
    v=translate(o['vista'],*u)
    if sh.dwithin(jard,v,.37) or sh.intersects(net,v)or (not arbol and sh.dwithin(lim,v,.28)):continue
    destino=p
    break
   if destino is not None:break
  if destino is None:raise ValueError((i,cl,o['tipo'],ori,'sin posición'))
  c=mt.copy();c[9::2]+=p-ori;c[10]+=cota(p)-z0
  c=c.astype('<f4')
  assert np.array_equal(c[:9],mt[:9]) and orillas(p)==cl
  pie=c[9:]-np.array(arbolado()[o['base']['modelo']]['centro'])@c[:9].reshape(3,3)
  assert np.linalg.norm(p-pie[::2])<.00078 and abs((c[10]-mt[10])-(cota(p)-z0))<.00002
  cambios.append(dict(id=i,path=o['base']['nombre'],tipo=o['tipo'],uso='verde',antes=mt,matrix=c,razon=razon[i],anterior=ori,nuevo=p,distancia=np.linalg.norm(p-ori),clase=int(cl)))
  resto[i]=dict(o,p=p,vista=v,geo=q)
 assert not conflictos(resto,jard,accesos,marcha)
 print('Recolocados',len(cambios),np.round(np.percentile([o['distancia']for o in cambios],[0,50,95,100]),2),flush=True)
 save(root/'verde.json',dict(obra=sha(root/'obra.json'),evaluados=len(g),cambios=cambios,terreno=obra['terreno']))
 return cambios
if __name__=='__main__':colocacion(Z/sys.argv[1])
