from reparto import *
def definitivo():return np.load(C/'hq.npy')
def nuevas_posiciones():
 r=read(D/'lugar3.json');ii=np.array([v['ix']for v in r]);p=np.array([v['pos']for v in r])
 assert all(v['cambio'] for v in r)
 pos=xz.astype(float);pos[ii]=p
 return r,pos
def junco():
 t=definitivo();r,pos=nuevas_posiciones();mov=np.array([v['ix']for v in r])
 a=cKDTree(pos);plantado=[];espaciado=[]
 with np.load(C/'zonacosta.npz')as f:dc=f['dc'];zona=f['zona'];nivel=f['agua']
 with np.load(C/'litoral.npz')as f:real=f['y']
 # Reubicar los nueve pies alcanzados por el nuevo perfil. Solo los carrizos toleran quedar justo sobre el nivel medio.
 ix=np.flatnonzero(ndi.maximum_filter(t!=h,3)[celda(*pos.T)])
 y=suelo(pos[ix],t)
 elevados=ix[(y<.85)&(suelo(pos[ix])>.85)]
 print('ajustar',elevados,flush=True)
 assert not np.isin(elevados,mov).any()
 orillas=np.flatnonzero((tipos=='carrizo')&(abs(dc[celda(*pos.T)])<49.))
 origen=celda(*pos[orillas].T)
 near=suelo(pos[orillas],t)-nivel[origen]
 dl=cKDTree(pos[orillas]).query(pos[orillas],k=2)[0][:,1]
 source=orillas[((near>.45)&(near<1.6)&(dl<11.))|((near>.28)&(near<=.45)&(dl<2.58))]
 source=np.setdiff1d(source,np.r_[mov,elevados])
 antes=pos[source]
 if len(source)>1630:source=source[np.argsort(-suelo(antes,t)+nivel[celda(*antes.T)])[:1630]]
 jx=np.r_[elevados,source]
 g=puntos(sel[jx]);tr=xy(ob[sel[jx]]);delta=tr-g[:,::2]
 qref=np.array([b['xz']for b in read(D/'hp_litoral.json')['picos'] if b['giro']>=33 and not any(k in b['lim']for k in ('navegable','apoyos','arroyo','vía'))])
 geom=cKDTree(qref)
 # Pocos grupos en rompientes abiertas. Favorecer pequeños entrantes llanos y plataformitas de transición.
 alt=ndi.gaussian_filter((dc<0).astype('f'),2.3)
 tk=cKDTree(np.vstack([equi(p,.95)for p in peatonal().values()]));to=cKDTree(np.vstack([equi(p,1.15)for p in ejes.values()]))
 dk,dw=mapa_d();hi=rv|campo['apoyos']|campo['navegable']|vigente()['respeto']
 seguro=ndi.maximum_filter(hi,3)|(vial<10)|(tren<10)
 muestras=qmc.Halton(d=2,seed=510).random(470)
 rnd=np.random.default_rng(2026121701)
 cauce=hidrografia()
 for k,j in enumerate(jx):
  inicio=pos[j];l=celda(*inicio);es_arbol=j in elevados
  if seguro[l]and not es_arbol:continue
  # Cada mata conserva la orientación y la escala. Los grupos se sitúan por pequeñas familias, no en filas uniformes.
  u=(muestras+rnd.random((1,2)))%1.
  dist=.65+u[:,1]**1.3*(13. if es_arbol else 23.)
  ang=u[:,0]*math.tau;p=inicio+dist[:,None]*np.stack([np.cos(ang),np.sin(ang)],1)
  b=celda(*p.T);s=grid(*p.T)
  ok=np.all((p+delta[k])//48==tr[k]//48,axis=1)&np.all(p//48==inicio//48,axis=1)
  ok&=(~seguro[b])&(campo['isla'][b]==campo['isla'][l])&(zona[b]==zona[l])&(pend[b]<(.38 if es_arbol else .31))
  ok&=(abs(real[b]-nivel[b])<.01)&(nivel[b]>0)&(dk[s]>70)
  if not ok.any():continue
  p=p[ok];dist=dist[ok];b=celda(*p.T)
  suelo0=suelo(p,t);z=suelo0-nivel[b]
  if not es_arbol:
   ok=(z>.058)&(z<.42)&(z<suelo(inicio[None,:],t)[0]-nivel[l]-.079)&(dc[b]<=15.)
   if zona[l]==1:ok&=z>.112
  else:ok=(z>.42)&(z<1.55)
  if not ok.any():continue
  p=p[ok];dist=dist[ok];z=z[ok];b=celda(*p.T)
  dmin=a.query(p,distance_upper_bound=4.)[0].clip(0,4)
  ok=(dmin>(1.23 if es_arbol else 1.48))&(tk.query(p,distance_upper_bound=9.)[0]>5.)&(to.query(p,distance_upper_bound=9.)[0]>6.)
  if not ok.any():continue
  p=p[ok];dist=dist[ok];z=z[ok];dmin=dmin[ok];b=celda(*p.T)
  eco=alt[b];picos=geom.query(p,distance_upper_bound=16.)[0].clip(0,16)
  score=.077*dist+.68*np.abs(dmin-2.85)+1.4*pend[b]+.02*rnd.random(len(p))
  if not es_arbol:score+=picos*.119-1.6*eco+abs(z-.228)*2.8
  else:score=dist-.26*dmin+1.6*pend[b]
  puente=False
  for u0 in np.argsort(score)[:17]:
   p1=p[u0]
   if plantado and np.min(leng(p1-np.asarray(plantado)))<1.68:continue
   seg=inicio+(p1-inicio)*np.linspace(0,1,int(dist[u0]/.45)+5)[:,None]
   cc=celda(*seg.T);agua0=nivel[l]
   if np.any(hi[cc]):continue
   perfil=suelo(seg,t)
   if not es_arbol:
    if np.min(perfil-agua0)<.021:continue
    if np.max(perfil)>suelo(inicio[None,:],t)[0]+.59:continue
    if agua0>1. and np.min(perfil-cauce.top(seg))<.021:continue
   elif np.min(perfil)<perfil[0]-.003:continue
   plantado.append(p1)
   espaciado.append(dict(ix=j,id=ob['ids'][sel[j]],pos=p1,anterior=g[k],tipo=tipos[j],causas=['cambio_orilla' if es_arbol else 'carrizal'],cambio=True,altura=z[u0],mar=zona[l],m=dist[u0],giro=picos[u0]))
   puente=True;break
  if es_arbol and not puente:print('mirar',j,flush=True)
 print('traslados',len(espaciado),Counter(v['mar']for v in espaciado),np.percentile([v['m']for v in espaciado],[0,50,90,100]),flush=True)
 print('sin ubicar',set(elevados)-{a['ix']for a in espaciado},flush=True)
 (D/'junco.json').write_bytes(enc(espaciado))
if __name__=='__main__':junco()
