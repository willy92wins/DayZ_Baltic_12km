from reconteo import *
def traslada(geom,delta):
 g=np.repeat(np.asarray([geom],dtype=object),len(delta))
 q,i=sh.get_coordinates(g,return_index=True)
 return sh.set_coordinates(g,q+delta[i])
def resolver(nombre,previa,out,extras=None):
 lista=read(D/(nombre+'.json'));dic=read(D/(previa+'.json'))
 ids=[a['ix']for a in lista];loc={j:n for n,j in enumerate(ids)}
 p0=np.array([a['pos']for a in lista])
 activos=np.array([a['ix']for a in dic.values() if a['casos']or a['pendiente']])
 z=arbol();dk,dw=mapa_d();s0=grupo_lineas(list(peatonal().values())+([] if extras is None else list(extras.values())))
 so=ejes_arbol();rt=ferro_arbol();ro=obras()
 orig=np.array([a['anterior']for a in lista]);shift=xy(ob[sel[ids]])-orig[:,::2]
 fija=qmc.Halton(d=2,seed=347).random(1280)
 sil=silueta(activos,max_alt=4.25);hoja=bajo(activos,3.98 if previa=="residuo2"else 2.38)
 old=Counter();plantado=0
 for n,j in enumerate(activos):
  a=dic[str(j)];i=loc[j];elem=lista[i]
  delta=shift[i];b=orig[i,::2];lim=48*(b//48);lt=48*((b+delta)//48)
  # Los pies de un puñado de plantas cruzaban ya el límite del cuadrante.
  # Para estos casos se elige dentro de la celda nativa del objeto, raíz y pivote juntos.
  if previa=='residuo2' or (extras is not None and (iz:=np.any(lim!=lt))):lim=lt
  izq=np.maximum(lim,lt-delta)+.00155;der=np.minimum(lim,lt-delta)+47.99845
  cand=izq+fija*(der-izq)
  u=fija[:,0]*np.pi*2
  cerca=b+np.stack([np.cos(u),np.sin(u)],1)*(.78+13.8*fija[:,1]**1.4)[:,None]
  p=np.vstack([cand,cerca[(cerca>=izq).all(1)&(cerca<=der).all(1)]])
  if (izq>=der).any():continue
  t=celda(*b);d=celda(*p.T);g=grid(*p.T)
  dst=leng(p-b)
  val=(dst>.94)&(dst<34)&(dk[g]>2)&(dw[g]>3)&(rv[d]==rv[t])&(campo['isla'][d]==campo['isla'][t])
  val&=~(campo['apoyos'][d]|campo['navegable'][d])&(pend[d]<.36)
  if not campo['nucleo'][t]:val&=~campo['nucleo'][d]
  p=p[val];dst=dst[val]
  if not len(p):continue
  vecinos=leng(p0-b)<40;vecinos[i]=False
  d0=z.query(p,distance_upper_bound=3.12)[0].clip(0,3.12)
  if vecinos.any():d0=np.minimum(d0,cKDTree(p0[vecinos]).query(p)[0])
  paso=1.04 if forestal(j)else .78
  ok=d0>paso;p=p[ok];dst=dst[ok];d0=d0[ok]
  if not len(p):continue
  d=celda(*p.T);g=grid(*p.T)
  score=.18*dst+np.abs(denso[t]-denso[d])*2+pend[d]*2.05-.64*np.minimum(d0,2.2)+2.2*(hum[d]!=hum[t])
  score+=.91*np.maximum(0,(elem['r']+1.)-np.minimum(dk[g],dw[g])*.1)
  if tipos[j]=='carrizo':score+=dw[g]*.042
  for batch in np.array_split(np.argsort(score),1+len(score)//32):
   vp=p[batch];mov=vp-xz[j]
   va=traslada(sil[n],mov);vb=traslada(hoja[n],mov)
   ok=(distancias(s0,va,2.)>1.31)&(distancias(so,va,2.4)>2.01)&(distancias(rt,va,4.2)>3.2)&(distancias(ro,va,1.3)>.66)
   ok&=(distancias(s0,vb,.92)>.59)&(distancias(so,vb,1.42)>1.12)&(distancias(ro,vb,.75)>.22)
   if not np.any(ok):continue
   success=False
   for q in vp[ok]:
    seg=b+(q-b)*np.linspace(0,1,int(leng(q-b)/.38)+2)[:,None]
    wet=dw[grid(*seg.T)]==0
    if np.any(wet):
     if not wet[0]or np.any(np.diff(wet.astype(int))>0):continue
     if np.sum(wet)*.38>3.1:
      ground,y=revisar(seg,final())
      if np.any(y>ground):continue
    elem['cambio']=True;elem['pos']=q;p0[i]=q
    plantado+=1;success=True;break
   if success:break
 print('adaptados',plantado,len(activos),flush=True)
 save(D/(out+'.json'),lista)
if __name__=='__main__':resolver(*sys.argv[1:])
