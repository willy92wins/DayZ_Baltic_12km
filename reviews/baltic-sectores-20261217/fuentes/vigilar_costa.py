from contacto_litoral import *
from ensamblar_g import enlazar
from dibuja_costera import tierra
nuevo=D/'N1'
meta0=read(RUTA/'wrp.json')
assert meta0['wrp']=='91e78baccacad6eda3ef2207ff9b985f7c1f1eea44f06c9ae5af1b734664ddf1'
def cargar_par():
 assert WRK.name=='llanura'
 x=cargar();a=x['t'];b=np.load(WRK/'final/propuesta.npy')
 v=read(WRK/'final/cambios.json')
 assert meta0['alturas']==v['wm']==code(a.tobytes())and code(b.tobytes())==v['wn']
 i=np.flatnonzero(a!=b)
 assert len(i)==v['nodos']==185 and np.max(b-a)==0.
 assert x['seguro'].flat[i].all()and np.max(a-b)<.579
 return x,a,b,i
def muestrar(l,paso=.30):
 p=np.asarray(l)
 if len(p)<2:return p
 h=np.linalg.norm(np.diff(p,axis=0),axis=1)
 d=np.r_[0,np.cumsum(h)]
 y=np.linspace(0.,d[-1],1+int(np.ceil(d[-1]/paso)))
 return np.stack([np.interp(y,d,c) for c in p.T],1)
def medidas(x,a,b,i):
 p=mundo(i);arbol=cKDTree(p)
 p2=read(RUTA/'lineas.json')
 l=read(RUTA/'reparto5.json');g=read(RUTA/'llegadas5.json')
 assert len(l)==74 and len(g)==14 and len(p2['caminos'])==108
 samples=dict(itinerarios=np.vstack([muestrar(t)for t in p2['caminos']]),
   ubicaciones=np.array([v['p']for u in l for v in [u,*u['variantes']]]),
   ultimos=np.vstack([muestrar(t['tramo'])for t in l if len(t.get('tramo')or [])>1]),
   llegadas=np.vstack([muestrar(t['p'])for t in g.values()]),
   fotos=np.asarray([[f['x'],f['z']]for f in read(E/'capturas.json')]))
 assert len(samples['ubicaciones'])==222
 with np.load(B/'campos.npz')as r:
  for k in ('p','borde'):samples[k]=r[k][:,::2]
 guardias={}
 for k,u in samples.items():
  d=arbol.query(u)[0]
  assert d.min()>8.49,(k,d.min())
  guardias[k]=dict(n=len(d),distancia=float(d.min()))
  if k not in ('p','borde')and d.min()<20:assert np.array_equal(tierra(a,u),tierra(b,u))
 assert guardias['p']['n']==809839
 # Huella exacta de las seis caras por nodo. No se toca ningún punto de área positiva del humedal.
 soporte=sh.polygons(mundo(i[:,None]+HX))
 assert np.all(abs(sh.area(soporte)-108.)<1.e-5)
 f=sh.union_all(soporte)
 mundo0=mundo(np.flatnonzero(x['humedal']))
 cerca=mundo0[arbol.query(mundo0)[0]<18.]
 pix=sh.box(*(cerca-3.).T,*(cerca+3.).T)
 inter=sh.intersection(pix,f)
 assert (sh.area(inter)==0.).all()
 bordes=sh.get_coordinates(inter)
 if len(bordes):assert np.max(abs(tierra(a,bordes)-tierra(b,bordes)))<2.e-10
 assert np.sum((a!=b)&x['humedal'])==0 and set(x['zona'].flat[i])=={1,3,4}
 with np.load(B/'situacion.npz')as r:
  for k in ('reserva','isla','navegable','apoyos','firme','tren','nucleo'):
   assert not ndi.maximum_filter(r[k].astype(bool),3).flat[i].any(),k
  camino=min(r['dvial'].flat[i]);ffcc=min(r['dtren'].flat[i])
  assert min(camino,ffcc)>=18
 with np.load(B/'zonasv.npz')as r:assert not ndi.maximum_filter(r['respeto'].astype(bool),3).flat[i].any()
 # Cada triángulo nuevo está a su altura anterior o más bajo en todo punto, sin pérdida de sección por relleno.
 diff=(a-b).flat[i];volumen=36.*np.sum(diff,dtype=float)
 # Los contactos con posiciones de vegetación se recalculan sobre las dos caras, no con la altura del vértice más cercano.
 s=datos();idx=s['indices'];pesos=s['pesos']
 pa=(a.ravel()[idx]*pesos).sum(1);pb=(b.ravel()[idx]*pesos).sum(1)
 assert np.allclose(tierra(a,s['pie'][:,::2]),pa,rtol=0,atol=1.e-10)
 d=pb-pa;impacto=abs(d)>1.e-7
 assert np.max(abs(d))<.175 and (d<=0.).all()and np.min(pb[impacto])>.94999
 reg=read(E/'especies.json')
 kinds=Counter(reg[str(v)]['tipo']for v in s['modelo'][impacto])
 assert 'tronco'not in kinds
 # Proteger los niveles de láminas locales, incluido el margen de tierra seca de cada ejemplar.
 n=x['nivel'].ravel()[idx].max(1)
 assert (pb[impacto]>.1+n[impacto]).all()
 assert np.max(abs(d[~impacto]),initial=0.)<2.e-7
 print('Apoyos protegidos y reubicación vertical',guardias,dict(kinds),flush=True)
 g=dict(anterior=meta0['wrp'],nodos=len(i),humedal_m2=float(sh.area(inter).sum()),huella_m2=float(f.area),
    pixeles_proximos=len(pix),contactos_límite=len(bordes),resguardos=guardias,via_min_m=camino,tren_min_m=ffcc,
    volumen_rebajado_m3=volumen,alzado_maximo_m=np.max(b-a),plantas=int(impacto.sum()),por_tipo=kinds,altura_minima_m=np.min(pb[impacto]),maximo_asiento_m=np.max(abs(d)),costa=read(WRK/'final/cambios.json'))
 return g,s,d
def comprobar():
 x,a,b,i=cargar_par()
 g,s,d=medidas(x,a,b,i)
 save(WRK/'final/resguardo.json',g)
 print(g['plantas'],g['huella_m2'],g['humedal_m2'],g['volumen_rebajado_m3'],flush=True)
if __name__=='__main__':comprobar()
