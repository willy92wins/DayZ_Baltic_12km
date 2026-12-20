from reparto_urbano import *
@lru_cache(1)
def cubierta():
 h1=terreno_final();mojado=vigente()['agua']|vigente()['orillas']
 cubre=ndi.maximum_filter(mojado,3)[::3,::3].copy()|rv|hum|campo['navegable']|campo['apoyos']|(h1<1.10)
 dv=ndi.distance_transform_edt(~cubre).astype('f')*6
 y=ndi.maximum_filter(h1,3)-ndi.minimum_filter(h1,3)
 ok=(dv>=12)&(vial>=12)&(tren>=12)&(y<1.30)
 ok[:7]=ok[-7:]=False;ok[:,:7]=ok[:,-7:]=False
 area=ndi.uniform_filter(ok.astype('f'),11)
 a=xz.copy()
 with np.load(C/'vegetacion.npz')as n:
  ix=n['planta'][n['traslado']];d=n['nuevo'][n['traslado']].astype(float)-n['antes'][n['traslado']].astype(float);a[ix]+=d[:,::2]
 ar=cKDTree(a[(tipos=='conifera')|(tipos=='frondosa')]);mad=cKDTree(a[(tipos=='tronco')|(tipos=='matorral')])
 wl=ndi.maximum_filter(vigente()['agua'],3)[::3,::3]
 dist_agua=ndi.distance_transform_edt(~wl).astype('f')*6
 return h1,dv,ok,area,y,ar,mad,dist_agua
def buscar(s,vecinos):
 h1,dv,ok,area,y,ar,mad,da=cubierta()
 u,v=celda(*np.float64(s['ref']))
 u0=max(0,u-72);v0=max(0,v-72);i,j=np.where(ok[u0:u+73,v0:v+(110 if s['id']=='L0091' else 73)]);i+=u0;j+=v0
 puntos=np.c_[j*6,N-i*6].astype(float);id0=s['id'];t=s['tipo'];mayor=t in ('Ciudad','Cabecera')
 tab=tablero();md,mi=[],[];clases=['carretera','pista','sendero']
 for key in clases+['tren']:
  d,k=tab[key].query(puntos);md.append(d);mi.append(k)
 md=np.asarray(md).T;mi=np.asarray(mi).T
 adm=(md[:,:3].min(1)>=(10 if mayor else 8))&(md[:,3]>16)
 pen=np.array([0,6,14]if mayor else [0,2,5]) if t in poblacion else np.ones(3)
 if id0=='L0000':adm&=puntos[:,0]<2330
 if id0=='L0104':adm&=puntos[:,0]>2515
 if id0=='L0091':adm&=(puntos[:,0]>=2810)
 if id0=='L0126':adm&=(np.linalg.norm(puntos-s['ref'],axis=1)<145)
 if t in ('Marítimo','Costa') and id0!='P04':adm&=da[i,j]<95
 if t=='Reserva':adm&=ndi.distance_transform_edt(~rv)[i,j]<43
 if vecinos:
  zz=np.asarray([a['p']for a in vecinos])
  sep=cKDTree(zz).query(puntos)[0]
  adm&=sep>=(215 if id0.startswith('L')and id0!='L0104'else 79)
 else:sep=np.full(len(puntos),1000.)
 delta=leng(puntos-s['ref'])
 zona=area[i,j]
 sel0=np.flatnonzero(adm&(delta<=(580 if id0=='L0091'else 340))&((md[:,:3].min(1)<50)|(id0=='P01')))
 if not len(sel0):return []
 fore=ar.query_ball_point(puntos[sel0],8.,return_length=True)
 under=mad.query_ball_point(puntos[sel0],6.,return_length=True)
 comp=(fore*6.4+under*1.8+y[i,j][sel0]*28+delta[sel0]*.37+(1.-zona[sel0])*(36 if mayor else 12)+np.maximum((405 if id0.startswith('L')else 180)-sep[sel0],0)*.20)
 if t in ('Marítimo','Costa') and id0!='P04':comp+=.47*abs(da[i,j][sel0]-26)
 if t in ('Bosque','Reserva'):comp+=20*np.maximum(0,.66-denso[i,j][sel0])
 val=md[sel0,:3]+pen[None,:]+comp[:,None];val[md[sel0,:3]>48]=1e6
 if id0=='P01':val[:]=comp[:,None]
 hall=[];mask=mascara2()['tren']
 for ix in np.argsort(val.ravel())[:3000]:
  l,c=divmod(int(ix),3)
  if val[l,c]>=1e6:break
  b=sel0[l];a,b0=i[b],j[b];p=puntos[b];k=clases[c]
  if any(leng(r['p']-p)<45 for r in hall):continue
  q=tab[k].data[mi[b,c]]if id0!='P01'else p
  r=equi(np.array([p,q]),.8)
  m=grid(*r.T);e=celda(*r.T)
  if np.any((vigente()['agua'][m]|vigente()['orillas'][m])|mask[m]|rv[e]|hum[e]|campo['apoyos'][e]|campo['navegable'][e]):continue
  yy=suelo(r,h1)
  grad=float(np.max(abs(np.diff(yy)))/max(.001,leng(r[1]-r[0]))) if len(r)>1 else 0
  if grad>.18:continue
  distancia=round(float(leng(p-q)),1)
  sit=dict(p=p,y=round(float(h1[a,b0]),3),sector=1+sector(*p),clase=k if id0!='P01'else 'lancha',enlace=q.round(2),acceso=distancia,delta=round(float(delta[b]),1),
           desnivel=round(float(y[a,b0]),3),pendiente=round(grad*100,1),arboles=int(fore[l]),bajos=int(under[l]),ferro=round(float(md[b,3]),1),agua=round(float(da[a,b0]),1),
           apto=round(float(zona[b])*100),orientacion=round(float(np.degrees(np.arctan2(*(q-p))))%360,1))
  hall.append(sit)
  if len(hall)>=3:break
 return hall
def situar(salida):
 lista=[]
 for s in solicitudes():
  opciones=buscar(s,lista)
  if not opciones:print('SIN',s['id'],s['nombre'],flush=True);continue
  a=opciones[0];lista.append({**s,**a,'variantes':opciones[1:]})
  print(s['id'],s['nombre'],*a['p'].astype(int),a['clase'][:2],a['acceso'],a['delta'],a['arboles'],a['agua'],flush=True)
 save(D/(salida+'.json'),lista)
 print('TOTAL',len(lista),'árboles',sum(a['arboles']for a in lista),'variantes',sum(len(a['variantes'])for a in lista))
if __name__=='__main__':situar(sys.argv[1])
