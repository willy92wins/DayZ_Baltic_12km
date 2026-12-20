from entradas import *
from arranques import cubierta
def entornos(root,tag):
 bases=read(D/'lotes3.json')
 ac=Accesos(root,tag)
 capa=ac.agua|mascara2()['tren'];reservado=ac.reserva
 tab=tablero();dr=ndi.distance_transform_edt(~rv)*6
 _,_,ok,area,y,ar,mad,da=cubierta()
 ar=cKDTree(ac.a[(tipos=='conifera')|(tipos=='frondosa')])
 mad=cKDTree(ac.a[(tipos=='tronco')|(tipos=='matorral')])
 dist=ndi.distance_transform_edt(~(ac.agua[::3,::3]))*6.
 bordes=np.array([(k,l)for k in range(-6,7,2)for l in range(-6,7,2)])
 ganados=[]
 for s in bases:
  peter=s['id']=='L0096'
  if not s['arboles'] and not s['revisar'] and not peter:continue
  # Proponer una posición aprovechando un claro contiguo. No alterar la población vegetal ni el terreno.
  centro=np.array([7372.,9615.])if peter else np.array(s['p'])
  antena=s['clase']=='lancha'
  mayor=s['tipo']in ('Ciudad','Cabecera')
  r=112 if peter else 68 if s['revisar']else 32
  if antena:r=29
  ell=np.arange(-r,r+1,2)
  v=centro+np.stack(np.meshgrid(ell,ell),-1).reshape(-1,2)
  ii,jj=celda(*v.T);m=ok[ii,jj]&(leng(v-centro)<=r)
  if not peter:m&=(leng(v-s['ref'])<=s['delta']+(65 if s['revisar']else 36))
  else:m&=(v[:,1]<9644)&(v[:,0]>7180)
  if s['tipo']in ('Marítimo','Costa') and s['id']!='P04':m&=da[ii,jj]<95
  if s['tipo']=='Reserva':m&=dr[ii,jj]<70
  if s['id']=='P08':m&=(da[ii,jj]>43)
  if s['id']=='P23':m&=(v[:,0]>3660)
  for a in bases:
   if s is a:continue
   minimo=196 if s['osm'] and a['osm'] else 90
   m&=leng(v-a['p'])>min(minimo,leng(np.array(s['p'])-a['p'])-.02)
  for a in s['variantes']:m&=leng(v-a['p'])>32.
  for k in ('carretera','pista','sendero','tren'):
   m&=tab[k].query(v)[0]>(16 if k=='tren'else 10 if mayor else 8)
  m&=~(capa[grid(*v.T)]|reservado[ii,jj])
  m&=ar.query_ball_point(v,8.,return_length=True)==0
  m&=ac.arbol.query(v)[0]>2.64
  v=v[m]
  if not len(v):continue
  ii,jj=celda(*v.T);bajos=mad.query_ball_point(v,6.,return_length=True)
  opciones=[s['clase']] if not peter and (s['clase']=='carretera'or s['id']in ('P23','P11','P08')or antena)else ['sendero','pista','carretera']
  winner=1.e7;dato=None
  for k in opciones:
   if antena:q=v.copy();d=np.zeros(len(v))
   else:
    d,kk=tab[k].query(v);q=tab[k].data[kk].round(2)
   u=d<=(53 if peter else min(48,max(28,s['acceso']+15)))
   u&=ac.arbol.query(q)[0]>2.5
   weight=leng(v-centro)*.24+leng(v-s['ref'])*.10+d*.48+bajos*1.41+16*y[ii,jj]+10*(1-area[ii,jj])+(3. if k!=s['clase']else 0)
   if peter:weight+=.17*leng(v-[7374,9654])
   for j in np.argsort(weight+1.e7*(~u))[:140]:
    if not u[j] or weight[j]>=winner:break
    p=v[j];f=q[j]
    g=equi(np.array([p,f]),.21)if not antena else p[None]
    if np.any(capa[grid(*g.T)]|reservado[celda(*g.T)]):continue
    ys=suelo(g,ac.t)
    grad=np.max(abs(np.diff(ys))/np.maximum(leng(np.diff(g,axis=0)),1.e-6)) if not antena else 0
    if grad>.165:continue
    cerca=ac.arbol.query_ball_point((p+f)/2,d[j]*.5+2.6)
    if len(cerca):
     a=ac.a[cerca];pf=f-p;r0=p+np.clip((a-p)@pf/max(.001,pf@pf),0.,1.)[:,None]*pf
     if np.min(leng(a-r0))<=2.56:continue
    desnivel=np.ptp(suelo(p[None]+bordes,ac.t))
    if desnivel>1.3:continue
    winner=weight[j];i1,j1=ii[j],jj[j]
    dato=dict(p=p.tolist(),y=round(float(ys[0]),3),sector=1+sector(*p),clase=k,enlace=f.tolist(),acceso=round(float(leng(p-f)),1),
      delta=round(float(leng(p-s['ref'])),1),desnivel=round(float(desnivel),3),pendiente=round(float(grad)*100,1),arboles=0,bajos=int(bajos[j]),
      ferro=round(float(tab['tren'].query(p)[0]),1),agua=round(float(da[i1,j1]),1),apto=round(area[i1,j1]*100),orientacion=round(float(np.degrees(np.arctan2(*(f-p))))%360,1),
      vegetacion8=len(ac.arbol.query_ball_point(p,8.)),revisar=0)
  if dato:
   if peter:
    ant={k:s[k]for k in s['variantes'][0]};s['variantes']=[ant,s['variantes'][1]]
    s['nombre']='Peterhof · estación'
    s['nota']='Servicios y parada al sur del tren. Reservar la costa para los jardines de Peterhof y la llegada desde el trazado litoral. La alternativa B queda en la costa.'
   ganados.append(s['id']);s.update(dato)
 puntos=np.array([s['p']for s in bases])
 dd,jj=cKDTree(puntos).query(puntos,2)
 for j,s in enumerate(bases):
  s['siguiente']=bases[jj[j,1]]['nombre'];s['separacion']=round(dd[j,1],1)
  for a in [s]+s['variantes']:
   p=np.array(a['p']);q=np.array(a['enlace'])
   assert abs(suelo(p[None],ac.t)[0]-a['y'])<.001 and a['sector']==sector(*p)+1,(s['id'],p)
   assert a['clase']=='lancha'or tab[a['clase']].query(q)[0]<.009
   g=equi(np.array([p,q]),.19)if a['clase']!='lancha'else p[None]
   assert not (capa[grid(*g.T)]|reservado[celda(*g.T)]).any(),s['id']
   pf=q-p;cerca=ac.arbol.query_ball_point((p+q)/2,leng(pf)*.5+2.6)
   u=ac.a[cerca];tt=np.clip((u-p)@pf/max(.001,pf@pf),0.,1.)
   r1=leng(p+tt[:,None]*pf-u)
   a.update(revisar=int(np.sum(r1<=2.5)),arboles=int(ar.query_ball_point(p,8.,return_length=True)),bajos=int(mad.query_ball_point(p,6.,return_length=True)),vegetacion8=int(ac.arbol.query_ball_point(p,8.,return_length=True)))
 print('Ganados',ganados,'rev',[(s['id'],s['revisar'],s['arboles']) for s in bases if s['revisar']or s['arboles']],'separación mínima',dd[:,1].min(),flush=True)
 save(root/'pueblos.json',bases)
 out=read(root/'entradas2.json')
 for v in bases:
  if v['id']in out and v['id']in ganados:
   p=np.array(v['p']);f=None
   for dista in [max(300,int(ac.canto.query(p)[0]*1.4+52)),950,1220]:
    f=ac.salida(p,dista)
    if f:break
   print(v['nombre'],p,'a',f['metros']if f else '-',f['pendiente']if f else '-',flush=True)
   out[v['id']]=f
 save(root/'llegadas.json',out)
if __name__=='__main__':entornos(D/sys.argv[1],sys.argv[2])
