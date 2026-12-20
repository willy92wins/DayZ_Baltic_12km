from perfilar_bajos import *
from ensamblar_g import enlazar
from dibuja_costera import tierra
ORIG=D/'N1';DEST=D/'O1'
m0=read(ORIG/'wrp.json')
assert m0['wrp']=='b35c2794671e0142a736d90350eacd14d9f4f5b580d548ab02bdd924ebecb78a'
def forma(t,x):
 h=t.copy()
 # Fondo y arranque de la orilla de Kingisepp. La punta toca un brazo que a 0,65 se independizaba.
 def xy(k):j,i=cel(np.array(k));return int(j*Z+i)
 k=xy([3144,7410]);u=xy([4176,8946])
 s=datos()
 a=k+2;b=a-Z
 # Este rodal apoya en una sola cara, compartida entre las dos cotas. Conservar su altura interpolada al variar la pendiente.
 w=s['pesos'];ids=s['indices']
 pesos=np.stack([(w*(ids==f)).sum(1)for f in [a,b]],1)
 pesos=pesos[pesos.sum(1)>1.e-10];assert pesos.shape==(1,2)
 h.flat[k]=.103;h.flat[k+1]=.558;h.flat[b]=.627
 h.flat[a]=t.flat[a]-(h.flat[b]-t.flat[b])*pesos[0,1]/pesos[0,0]
 # Pequeña lengua de Nezhnovo, manteniendo el árbol, el humedal y ambos fondos libres.
 h.flat[u]=.713;h.flat[u-Z]=-.2407
 cambios=np.flatnonzero(h!=t)
 assert len(cambios)==6 and x['seguro'].flat[cambios].all()and x['nivel'].flat[cambios].min()==.75
 assert np.max(h-t)<.034 and (h[h>t]<.63).all()and np.max(t-h)<.59
 angulos={}
 for nombre,zona in [('Kingisepp',np.r_[k,k+1,a,b]),('Nezhnovo',np.r_[u,u-Z])]:
  data=[]
  for nivel,(xy0,g0,v0),(xy1,g1,v1) in zip([.75,.65,.7,.8,.85],aristas(t,x['nivel'],zona),aristas(h,x['nivel'],zona)):
   def resumen(xy,g):return dict(codos=int((g>60).sum()),pico=float(g.max()),cercanos=[[p,angle]for p,angle in zip(xy,g)if angle>38])
   print(nombre,nivel,int(sum(g0>60)),int(sum(g1>60)),np.max(g0).round(2),np.max(g1).round(2),flush=True)
   assert (g1>60).sum()<=(g0>60).sum()and np.max(g1)<=np.max(g0)+3.6
   if nombre=='Kingisepp'and nivel==.75:
    seleccion=lambda v,g:float(g[np.all(v==[k,k+Z+1],axis=1)][0])
    assert seleccion(v0,g0)>95 and seleccion(v1,g1)<50
   data.append(dict(nivel=nivel,antes=resumen(xy0,g0),despues=resumen(xy1,g1)))
  angulos[nombre]=data
 return h,cambios,angulos
def continuidad(a,b,idx):
 # Comprobar todos los intervalos intermedios que cambian la conectividad local. Los puntos con los mismos vecinos y el mismo signo no pueden abrir una lengua.
 c=(idx[:,None]+np.r_[0,HX]).ravel()
 cortes=np.unique(np.clip(np.r_[a.flat[c],b.flat[c],.50,.65,.70,.75,.80,.85,1.01].astype(float),.5,1.01))
 resumen=[]
 for d,e in zip(cortes,cortes[1:]):
  y=(d+e)*.5
  cambio=(a.flat[idx]<y)!=(b.flat[idx]<y)
  if not cambio.any():continue
  # Cada nodo que cambia a húmedo enlaza con una cara húmeda. La adición en el fondo no puede formar una isla aislada.
  aa=a<y;bb=b<y
  def contar(v):
   wet,gw=ndi.label(v,tri);dry,gd=ndi.label(~v,tri)
   def areas(m):
    m0=np.unique(m.flat[c]);z=np.bincount(m.ravel())
    return sorted(int(z[k])for k in m0 if k>0)
   return dict(agua=gw,tierra=gd,agua_local=areas(wet),tierra_local=areas(dry))
  p,q=contar(aa),contar(bb)
  print('intervalo',round(d,4),round(e,4),p['agua'],q['agua'],p['tierra'],q['tierra'],flush=True)
  assert q['tierra']==p['tierra']and q['agua']in (p['agua'],p['agua']-1)
  assert len(p['tierra_local'])==len(q['tierra_local'])
  resumen.append(dict(inicio=d,fin=e,anterior=p,actual=q))
 return resumen
def muestrar(l,paso=.30):
 p=np.asarray(l)
 if len(p)<2:return p
 h=np.linalg.norm(np.diff(p,axis=0),axis=1)
 d=np.r_[0,np.cumsum(h)]
 y=np.linspace(0.,d[-1],1+int(np.ceil(d[-1]/paso)))
 return np.stack([np.interp(y,d,c) for c in p.T],1)
def medidas(x,a,b,i):
 p=mundo(i);arbol=cKDTree(p)
 p2=read(ORIG/'lineas.json')
 l=read(ORIG/'reparto5.json');g=read(ORIG/'llegadas5.json')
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
 assert np.sum((a!=b)&x['humedal'])==0 and set(x['zona'].flat[i])=={1}
 with np.load(B/'situacion.npz')as r:
  for k in ('reserva','isla','navegable','apoyos','firme','tren','nucleo'):
   assert not ndi.maximum_filter(r[k].astype(bool),3).flat[i].any(),k
  camino=min(r['dvial'].flat[i]);ffcc=min(r['dtren'].flat[i])
  assert min(camino,ffcc)>=18
 with np.load(B/'zonasv.npz')as r:assert not ndi.maximum_filter(r['respeto'].astype(bool),3).flat[i].any()

 s=datos()
 pies=s['pie'][:,::2]
 da=tierra(a,pies);db=tierra(b,pies)
 assert np.max(abs(da-db))<1.e-7
 return dict(anterior=m0['wrp'],nodos=len(i),humedal_m2=float(sh.area(inter).sum()),huella_m2=float(f.area),
    pixeles_proximos=len(pix),contactos_límite=len(bordes),resguardos=guardias,via_min_m=camino,tren_min_m=ffcc,
    balance_m3=float(36.*np.sum((a-b).flat[i],dtype=float)),alzado_maximo_m=np.max(b-a),plantas=0,error_pie_m=np.max(abs(da-db)))
def generar():
 assert WRK.name=='llanura'
 x=cargar();a=np.load(ORIG/'altura_prueba.npy');assert code(a.tobytes())==m0['alturas']
 b,i,ang=forma(a,x)
 topo=continuidad(a,b,i)
 ficha=medidas(x,a,b,i)
 ficha.update(giros=ang,pasos=topo,indice=i,antes=a.flat[i],despues=b.flat[i],xz=mundo(i),alturas=code(b.tobytes()))
 print('Suelo',ficha['huella_m2'],ficha['error_pie_m'],ficha['balance_m3'],flush=True)
 if 'grabar'in sys.argv:
  DEST.mkdir(exist_ok=True)
  hd=io.BytesIO();np.save(hd,b)
  put(DEST/'altura_prueba.npy',hd.getvalue());put(B/'hCostaO.npy',hd.getvalue())
  save(DEST/'bajos.json',ficha)
if __name__=='__main__':generar()
