from acceso_fino import *
from arranques import cubierta
def terminar(root):
 original=read(root/'reparto2.json');entrada=read(root/'llegadas2.json')
 a=Accesos(root,'hu')
 tab=tablero();_,_,ok,espacio,dy,_,_,da=cubierta()
 terreno=a.t
 m2=a.agua|mascara2()['tren']
 parque=ndi.distance_transform_edt(~rv)*6
 ar=cKDTree(a.a[(tipos=='conifera')|(tipos=='frondosa')]);mad=cKDTree(a.a[(tipos=='tronco')|(tipos=='matorral')])
 around=np.stack(np.meshgrid(np.arange(-6,7,2),np.arange(-6,7,2)),-1).reshape(-1,2)
 cambios=[]
 for s in original:
  if s['clase']=='lancha':continue
  if s['paso_libre']>=1.02 and s['ramaje']>=.61 and s['revisar']==0:continue
  point=np.array(s['p']);key=s['clase'];mayor=s['tipo']in ('Ciudad','Cabecera')
  ix=np.array(a.arbol.query_ball_point(point,142.),int);w=raices[ix].copy();w[:,::2]=a.a[ix]
  geom=sh.STRtree(silueta(ix,w,max_alt=2.6))
  hojas=bajo(ix,2.25);coords,inds=sh.get_coordinates(hojas,return_index=True)
  ramas=sh.STRtree(sh.set_coordinates(hojas,coords+(a.a[ix]-xz[ix])[inds]))
  rg=np.arange(-55,56,1)
  v=point+np.stack(np.meshgrid(rg,rg),-1).reshape(-1,2)
  i,j=celda(*v.T);m=ok[i,j]&(leng(v-point)<=78)&(leng(v-s['ref'])<=s['delta']+77.)
  if s['tipo'] in ('Marítimo','Costa') and s['id']!='P04':m&=da[i,j]<95
  if s['tipo']=='Reserva':m&=parque[i,j]<70
  if s['id']=='P08':m&=da[i,j]>42.
  for z in original:
   if z is not s:m&=leng(v-z['p'])>min(196 if s['osm']and z['osm']else 90,leng(point-z['p'])-.02)
  for z in s['variantes']:m&=leng(v-z['p'])>12
  for k in ('carretera','pista','sendero','tren'):m&=tab[k].query(v)[0]>(16 if k=='tren'else 10 if mayor else 8)
  m&=~(m2[grid(*v.T)]|a.reserva[i,j]);m&=a.arbol.query(v)[0]>2.64
  v=v[m];idx=celda(*v.T)
  if not len(v):print('sin sitio',s['id']);continue
  av=ar.query_ball_point(v,8.,return_length=True);mv=mad.query_ball_point(v,6.,return_length=True)
  base=tab[key];pt=base.data[base.query_ball_point(point,106.)].round(2)
  elem=cKDTree(pt).query(v,k=min(9,len(pt)))
  js,ks=np.where(elem[0]<46.)
  fin=pt[elem[1][js,ks]];ini=v[js]
  flat=(a.arbol.query(fin)[0]>2.57)&(av[js]<=max(2,s['arboles']))
  fin=fin[flat];ini=ini[flat];js=js[flat];ks=ks[flat]
  if not len(js):print('sin conexión',s['id']);continue
  lineas=np.stack([ini,fin],axis=1)
  puntos=sh.STRtree(sh.points(a.a[ix]))
  dist=distancias(puntos,sh.linestrings(lineas),4.)
  d0=(dist>2.54)
  r0=js[d0];q=fin[d0];p=v[r0];paths=sh.linestrings(lineas[d0])
  fis=distancias(geom,paths,8);vis=distancias(ramas,paths,8)
  peso=.34*leng(p-point)+av[r0]*8.4+mv[r0]*1.3+.18*leng(p-s['ref'])+.51*leng(p-q)+dy[idx][r0]*9+(1-espacio[idx][r0])*12
  peso+=np.maximum(1.38-fis,0)*5+np.maximum(1.-vis,0)*2
  usable=(fis>=1.02)&(vis>.61)
  mejor=None
  for l in np.argsort(peso+1.e7*~usable)[:1600]:
   if not usable[l]:break
   r=equi(np.array([p[l],q[l]]),.18)
   if (m2[grid(*r.T)]|a.reserva[celda(*r.T)]).any():continue
   yy=suelo(r,terreno)
   grad=np.max(abs(np.diff(yy))/np.maximum(leng(np.diff(r,axis=0)),1.e-6))
   if grad>.179:continue
   desnivel=np.ptp(suelo(p[l]+around,terreno))
   if desnivel>1.30:continue
   b=r0[l];t=celda(*p[l]);f=None
   if mayor:
    for dista in [max(300,int(a.canto.query(p[l])[0]*1.4+52)),1010]:
     f=a.salida(p[l],dista)
     if f:break
    if not f or f['metros']>entrada[s['id']]['metros']+94:continue
    entrada[s['id']]=f
   mejor=dict(p=p[l].tolist(),y=round(float(yy[0]),3),sector=1+sector(*p[l]),enlace=q[l].tolist(),acceso=round(float(leng(p[l]-q[l])),1),
      delta=round(float(leng(p[l]-s['ref'])),1),desnivel=round(float(desnivel),3),pendiente=round(float(grad)*100,1),arboles=int(av[b]),bajos=int(mv[b]),
      ferro=round(float(tab['tren'].query(p[l])[0]),1),agua=round(float(da[t]),1),apto=round(espacio[t]*100),orientacion=round(float(np.degrees(np.arctan2(*(q[l]-p[l]))))%360,1),
      vegetacion8=len(a.arbol.query_ball_point(p[l],8.)),revisar=0,tramo=[p[l].tolist(),q[l].tolist()],paso_libre=round(min(fis[l],8),2),ramaje=round(min(vis[l],8),2),raiz_min=round(min(dist[d0][l],8),2))
   break
  if mejor:s.update(mejor);cambios.append(s['id'])
  print(s['id'],s['paso_libre'],s['ramaje'],s['revisar'],round(leng(point-s['p']),1),flush=True)
 pos=np.asarray([u['p']for u in original]);dd,k=cKDTree(pos).query(pos,2)
 for j,s in enumerate(original):
  s['siguiente']=original[k[j,1]]['nombre'];s['separacion']=round(dd[j,1],1)
  if s['id']in entrada:assert np.allclose(s['p'],entrada[s['id']]['p'][0])
 print('adaptados',cambios,'mínimo',dd[:,1].min(),flush=True)
 save(root/'reparto3.json',original);save(root/'llegadas3.json',entrada)
if __name__=='__main__':terminar(D/sys.argv[1])
