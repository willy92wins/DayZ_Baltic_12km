from emplazamientos import *
from shapely import LineString
def colocar():
 h1,dv,ok,area,y,ar,mad,da=cubierta()
 lotes=read(D/'lotes.json')
 plantas=xz.copy()
 with np.load(C/'vegetacion.npz')as n:
  ix=n['planta'][n['traslado']];d=n['nuevo'][n['traslado']].astype(float)-n['antes'][n['traslado']].astype(float);plantas[ix]+=d[:,::2]
 orden=cKDTree(plantas);agua_m=vigente()['agua']|vigente()['orillas']
 cambios=[];tab=tablero();rz=mascara2()['tren'];reservado=rv|hum|campo['navegable']|campo['apoyos']
 dr=ndi.distance_transform_edt(~rv)*6
 for s in lotes:
  if s['clase']=='lancha' or not s['revisar'] and not s['arboles']:continue
  # Dentro del mismo claro. Primero conservar los 8 metros de solar, después acortar la acometida.
  c=np.array(s['p']);key=s['clase']
  v=c+np.asarray([(x,z)for x in range(-32,33,2)for z in range(-32,33,2)if x*x+z*z<33**2])
  i,j=celda(*v.T.astype(float));todo=ok[i,j]&(leng(v-s['ref'])<s['delta']+27)
  if s['tipo'] in ('Marítimo','Costa') and s['id']!='P04':todo&=da[i,j]<95
  if s['tipo']=='Reserva':todo&=dr[i,j]<257
  if s['id']=='P08':todo&=(da[i,j]>41)
  if s['id']=='L0000':todo&=v[:,0]<2330
  if s['id']=='L0104':todo&=v[:,0]>2515
  if s['id']=='L0126':todo&=(leng(v-s['ref'])<145)
  mayores=(s['tipo']in ('Ciudad','Cabecera'))
  d,k=tab[key].query(v);dt=tab['tren'].query(v)[0]
  todo&=(d<=min(46.,s['acceso']+7.5))&(dt>16.)
  for nombre in ('carretera','pista','sendero'):todo&=tab[nombre].query(v)[0]>=(10 if mayores else 8)
  for a in lotes:
   if s is a:continue
   minimo=196 if s['osm'] and a['osm'] else 90
   todo&=leng(v-a['p'])>min(minimo,leng(c-a['p'])-.02)
  for a in s['variantes']:todo&=leng(v-a['p'])>35
  orig=dict(s);mejor=1.e6
  conteo=ar.query_ball_point(v,8.,return_length=True);todo&=(conteo<=s["arboles"])
  bordes=np.array([(k,l)for k in range(-6,7,2)for l in range(-6,7,2)])
  for l in np.flatnonzero(todo):
   p=v[l];q=tab[key].data[k[l]].round(2)
   r=equi(np.array([p,q]),.25);m=grid(*r.T);e=celda(*r.T)
   if (agua_m[m]|rz[m]|reservado[e]).any():continue
   yy=suelo(r,h1)
   grad=float(np.max(abs(np.diff(yy)))/max(.001,leng(r[1]-r[0])))
   if grad>.18:continue
   a,b0=i[l],j[l]
   cerca=orden.query_ball_point(p,8)
   posibles=orden.query_ball_point((p+q)/2,leng(p-q)*.5+2.55)
   ids0=sh.dwithin(sh.points(plantas[posibles]),LineString([p,q]),2.50)
   rev=int(ids0.sum())
   arv=int(ar.query_ball_point(p,8.,return_length=True));baj=int(mad.query_ball_point(p,6.,return_length=True))
   if rev>orig['revisar']:continue
   yy0=suelo(p[None]+bordes,h1);desnivel=float(np.ptp(yy0))
   if desnivel>1.3:continue
   costo=rev*26+arv*16+baj*2.2+leng(p-c)*.37+abs(leng(p-s['ref'])-orig['delta'])*.12+9*y[a,b0]+.4*leng(p-q)+5*(1.-area[a,b0])
   if costo<mejor:
    mejor=costo
    s.update(p=p.tolist(),y=round(float(yy[0]),3),sector=1+sector(*p),enlace=q.tolist(),acceso=round(float(leng(p-q)),1),delta=round(float(leng(p-s['ref'])),1),
        desnivel=round(desnivel,3),pendiente=round(grad*100,1),arboles=arv,bajos=baj,ferro=round(float(dt[l]),1),agua=round(float(da[a,b0]),1),
        apto=round(float(area[a,b0])*100),orientacion=round(float(np.degrees(np.arctan2(*(q-p))))%360,1),vegetacion8=len(cerca),revisar=rev)
  if orig['p']!=s['p']:cambios.append(s['id'])
 pos=np.asarray([u['p']for u in lotes]);dd,k=cKDTree(pos).query(pos,2)
 for j,s in enumerate(lotes):
  s['siguiente']=lotes[k[j,1]]['nombre'];s['separacion']=round(dd[j,1],1)
  b=np.array(s['p']);q=np.array(s['enlace'])
  if s['clase']=='lancha':continue
  r=equi(np.array([b,q]),.19);m=grid(*r.T);e=celda(*r.T)
  assert not (agua_m[m]|rz[m]|reservado[e]).any(),s['id']
  assert tab[s['clase']].query(q)[0]<.008 and np.max(np.abs(np.diff(suelo(r,h1))))<.18*.19+.002
  cercanos=orden.query_ball_point((b+q)/2,leng(b-q)*.5+2.6)
  a=plantas[cercanos];u=q-b;t=((a-b)@u/(u@u)).clip(0,1)
  rev=np.sum(leng(b+u*t[:,None]-a)<=2.5)
  s["revisar"]=int(rev);assert abs(suelo(b[None],h1)[0]-s["y"])<.0006
 print('Ajustes',len(cambios),'Revisar',Counter(s['revisar']for s in lotes),'árboles',sum(s['arboles']for s in lotes),'mínimo',dd[:,1].min())
 print([(s['id'],s['nombre'],s['revisar'])for s in lotes if s['revisar']])
 save(D/'lotes3.json',lotes)
if __name__=='__main__':colocar()
