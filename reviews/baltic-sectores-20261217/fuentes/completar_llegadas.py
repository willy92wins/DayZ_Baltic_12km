from paso_ancho import *
def centrar(g,p):
 b=np.array(g.orig['pasos'][0]);c=g.k=='L0100'
 n=np.array(g.a.cruces['E4']['normal'] if c else next(v['dir']for v in read(D/'pasos.json')if leng(np.array(v['p'])-b)<.01))
 lo,hi=(6.375,6.25)if c else(2.2,2.2)
 e=equi(p,.10);u=e-b;w=u@n;pa=perp(n)
 delta=u@pa
 # Mantener la línea sobre el tablero y devolverla suavemente a la curva de llegada.
 for r in (3.3,2.4,1.65,1.1,.64):
  ok=abs(delta)<13.
  k=np.maximum(np.maximum(w-hi,-lo-w),0.)
  for t in (1.,.88,.75,.66):
   centro=e.copy()
   centro[ok]-=(t*(1.-fundir(k[ok]/r))*delta[ok])[:,None]*pa
   z=np.round(np.array(sh.simplify(sh.LineString(centro),.032).coords),3)
   a,_=g.diagnostico(z)
   uv=equi(z,.02)-b;q=uv@n;ms=(q>=-lo)&(q<=hi)&(leng(uv)<8.)
   d=np.abs(uv[ms]@pa).max()
   if a['invasion']==0 and a['tronco']>.9 and a['ramaje']>.59 and a['raiz']>1.63 and a['maxima']<16. and d<.55:
    return z,dict(centro=b,desvio_max_m=d,longitud_central=lo+hi,fraccion=t,transicion=r)
 raise RuntimeError(g.k)
def terminar(carpeta):
 a=Laderas()
 base=real/carpeta
 assert sha(base/'reparto4.json')==sha(D/'G1/reparto4.json') and sha(base/'vegetacion.npz')==sha(D/'D1/vegetacion.npz')
 assert read(base/'wrp.json')['alturas']==code(a.t.tobytes())
 lista=read(real/'lazos2.json')['rutas'];refs={};datos={};entradas={}
 for k,u in lista.items():
  g=a.tramo(k)
  antes,_=g.diagnostico(g.p)
  if k in cajas:u.update(read(real/('lazos3-'+k+'.json'))['solucion'])
  p=np.array(u['p']);op=None
  if u['pasos']:p,op=centrar(g,p)
  p=np.round(p,3);inicio=p[-1]
  assert np.max(abs(p[0]-np.asarray(a.puntos[k]['p'])))<.001
  p[0]=a.puntos[k]['p']
  assert np.max(abs(inicio-u['inicio']))<.0008
  u.update(inicio=inicio,p=p)
  a.urb[k]=u;g=a.tramo(k)
  f,m=g.diagnostico(p)
  assert f['pies']==f['otros']==f['invasion']==0 and f['raiz']>1.63 and f['ramaje']>.59 and f['tronco']>.9 and f['maxima']<=19.,(k,f)
  assert len(f['pasos'])==len(u['pasos'])==int(f['via']>0)
  assert abs(u['cota']-suelo(inicio[None,:],a.t)[0]-u['borde_cm']/100)<.008
  u.pop('coste',None)
  # Incorporar la longitud exacta sobre la polilínea y la distancia al tronco y a las ramas.
  r=sh.LineString(p)
  v=dict(u,cota=round(u['cota'],3),borde_cm=round(u['borde_cm'],1),metros=round(r.length,1),pendiente=round(f['maxima'],1),pies=f['pies'],arbustos=f['otros'],
   desnivel=round(f['altura'],2),por_camino=round(f['proporcion']),pasos=f['pasos'],paso_libre=round(f['tronco'],2),ramaje=round(f['ramaje'],2),raiz=round(f['raiz'],2))
  entradas[k]=v
  datos[k]=dict(antes=antes,propuesto=f,verificacion_paso=op,tramo_m=r.length,borde_cm=v['borde_cm'],nombre=a.puntos[k]['nombre'])
  print(k,a.puntos[k]['nombre'],v['metros'],v['pendiente'],v['ramaje'],v['borde_cm'],flush=True)
 assert len(entradas)==14 and sum(len(v['pasos'])for v in entradas.values())==2
 save(base/'llegadas5.json',entradas)
 save(base/'reparto5.json',read(D/'G1/reparto4.json'))
 save(E/'llegadas.json',dict(entrada=sha(base/'llegadas5.json'),reparto=sha(base/'reparto5.json'),terreno=code(a.t.tobytes()),metodo='Recorridos orientativos a pie desde un canto de carretera. Rasante del terreno cada 10 cm, sin tablas ni firme. Distancias en planta a huellas de colisión y proyección del follaje inferior, truncadas en 8 m. Criterio de selección en completar_llegadas.py.',puntos=datos))
