from contacto_lagos import *
def mover(t):
 lista=read(D/'B1/reubicadas.json');p,ix=posiciones()
 with np.load(D/'C1/pies.npz')as f:j=f['j'];d=f['d'];y=f['y']
 k=j[d<0]
 assert len(k)==6 and np.intersect1d(ix,k).size==0
 datos=read(D/'B1/reparto4.json');rutas=list(caminos().values())+list(ejes.values())+[v['p']for v in read(D/'B1/llegadas3.json').values()]
 for a in datos:
  for b in [a]+a['variantes']:
   rutas.append(b.get('tramo',[b['p'],b['enlace']]))
 carril=cKDTree(np.vstack([equi(l,.4)for l in rutas if len(l)>1]))
 ra,ag=mapa_d();rng=np.random.default_rng(5156)
 for i in k:
  v=puntos(sel[[i]])[0];o=v[::2];a0=ob['matrix'][sel[i],9:].astype(float)[::2]
  f=rng.uniform(-np.pi,np.pi,12000);l=rng.uniform(.134,1.,len(f))**1.48*(33 if i==2191560 else 21)
  m=o+np.c_[np.sin(f),np.cos(f)]*l[:,None]
  g=grid(*m.T);u=celda(*m.T);zona=celda(*o)
  v1=cat[str(mi[i])];margen=max(float(v1['radio']),min(4.5,float(v1['radioV'])))*leng(ob['matrix'][sel[i],:3])
  elegido=(m//48==o//48).all(1)&((m-o+a0)//48==a0//48).all(1)&(pend[u]<.23)
  elegido&=(ag[g]>0.)&(ra[g]>=10.*max(3.,.70+margen))&(carril.query(m)[0]>margen+1.85)
  elegido&=(rv[u]==rv[zona])&(hum[u]==hum[zona])&(campo['isla'][u]==campo['isla'][zona])&~(campo['apoyos'][u]|campo['navegable'][u]|campo['nucleo'][u])
  candidatos=m[elegido]
  cnt=Counter()
  orden=np.arange(len(candidatos));validos=p[(leng(p-o)<22.)&(np.arange(len(p))!=i)]
  if len(validos):dist=cKDTree(validos).query(candidatos)[0]
  else:dist=np.full(len(candidatos),25.)
  score=leng(candidatos-o)-np.clip(dist,0,3.8)*.45+pend[celda(*candidatos.T)]*3.
  elegido=False
  for z in np.argsort(score):
   if dist[z]<1.95:continue
   punto=candidatos[z]
   recorrido=np.linspace(o,punto,47)
   if i==2191560:
    # El abeto está en el borde de la celda. Seguir la ribera norte sin cortar el agua hasta el rellano.
    recorrido=equi([o,[11135.24,8731.41],[11114.53,8731.41],punto],.18)
   alto=suelo(recorrido,t)
   water=np.maximum(hidrografia().top(recorrido,.85),plano_agua()[0].top(recorrido))
   alto=np.maximum(alto,plano_agua('gravaV')[0].top(recorrido))
   distancia=alto-water
   if distancia[-1]<.108 or np.min(distancia)<min(-.19 if i==2191560 else -.156,distancia[0]-.028) or np.any(np.diff((distancia>.027).astype(int))<0) or np.sum(distancia<-.01)*cum(recorrido)[-1]/(len(recorrido)-1.)>2.65:
    cnt['agua']+=1;continue
   if min(asfaltos().dist(punto[None]))<1.6+margen:continue
   if not(ag[grid(*punto)]>0):continue
   dif=punto-o;pp=np.empty((1,3));pp[0]=[punto[0],alto[-1],punto[1]]
   if distancias(obras(),silueta(np.array([i]),pp,max_alt=4.4),3.)[0]<1.5:continue
   elegido=True;p[i]=punto
   print(i,'desplazamiento',round(float(leng(dif)),2),'agua',np.round(distancia[[0,-1]],3),'vecino',round(float(dist[z]),2),flush=True)
   lista.append(dict(ix=int(i),id=int(ob['ids'][sel[i]]),anterior=v,pos=punto,cambio=True,tipo=str(tipos[i]),r=float(margen),causas=['raíz junto al agua'],distancia=float(distancia[-1]),vecino=float(dist[z])))
   break
  if not elegido:print('sin sitio',i,len(candidatos),margen,cnt,flush=True)
 return lista
if __name__=='__main__':
 t=np.load(D/'D1/altura_prueba.npy');lista=mover(t)
 print('total',len(lista),flush=True)
 if len(lista)==7418:save(D/'D1/reubicadas.json',lista)
