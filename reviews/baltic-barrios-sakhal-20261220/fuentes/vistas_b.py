"""Una vista a pie por cada casa de Sakhal, con prioridad para el acceso y la casa vecina."""
from verificar_b import *
def margen(indice,g):
 if not len(indice):return np.full(len(g),50.)
 return sh.distance(g,indice.geometries[indice.nearest(g)])
def encuadre(s,verdes,datos,d,num,acento=False):
 j=d['tipo'];loc=d['k'];o=origen(d);p=np.array(d['acceso'][-1]);c=np.array(d['centro'])
 front=unidad(alzado(d,[[0.,1.]@giro(FRENTE[j[1:]])])[0]-o)
 dist0=dist(np.array(casa(d).exterior.coords)-c).max()
 # Los pies están a cota de tierra. No colocar al jugador encima de un objeto, una vía férrea o en agua.
 vias=calle.leer(s)
 bloques=[g for k,(n,g)in s.fijos.items()if k not in vias and int(s.row(k)['ids'])!=KASA]
 vecinos=[(v,casa(v))for v in datos if 'tipo'in v and v['id']!=d['id']]
 arte=[exterior(v)for v in datos if not('especie'in v or 'tipo'in v)]
 h,esc,rad,tip=datos_plantas(verdes)
 ok=dist(h[:,::2]-c)<47
 xy=h[ok,::2];rt=rad[ok];ty=tip[ok]
 r=np.maximum(rt[:,0],rt[:,1]*np.where(ty=='matorral',.86,.75))
 veg=list(sh.buffer(sh.points(xy),np.maximum(.05,r),quad_segs=5))
 v=sh.STRtree(veg);paso=sh.STRtree(bloques+[b for _,b in vecinos]+arte+[g for k,(n,g)in s.fijos.items()if k in vias])
 pared=sh.STRtree(bloques+[b for _,b in vecinos]+veg)
 verde=sh.STRtree(veg+bloques)
 ancho=max(7.,min(13.,dist0*1.77))
 radio=ancho*1.04+4.0+(num%4)*1.10
 x=np.linspace(-65,65,66);z=np.linspace(max(10.,dist0+5.4),max(25.,radio+7.),18)
 ang,ds=(t.ravel()for t in np.meshgrid(x,z))
 if acento:ds=ds*.73
 pos=c+(front@proyeccion(ang))*ds[:,None]
 puntos=sh.points(pos);m=margen(paso,puntos);w=margen(v,puntos)
 g=cot(pos,H);rr=np.array(sh.Point(0,0).buffer(.35,quad_segs=2).exterior.coords)[:-1]
 dt=np.ptp(cot((pos[:,None]+rr).reshape(-1,2),H).reshape(len(g),-1),axis=1)
 mask=(m>1.0)&(w>1.55)&(dt<.097)&(calidad(pos)==0)&(g>1.35)&(dist(pos-s.p)<137)
 mask&=sh.distance(casa(d),puntos)>4
 # Al menos cuatro visuales de las cinco centrales llegan hasta la propia fachada.
 centro=(c*.68+p*.32)
 f=unidad(centro-pos);u=f[:,::-1]*[1,-1]
 def ve(ind,y):
  seg=sh.linestrings(np.stack([pos,np.broadcast_to(y,pos.shape)],axis=1))
  yes=np.ones(len(pos),bool);yes[ind.query(seg,predicate='intersects')[0]]=False
  return yes
 llegadas=np.column_stack([ve(pared,centro+t*u*ancho)for t in (-.40,-.22,0,.22,.40)])
 puerta=ve(pared,p)
 mask&=llegadas[:,2]&puerta
 manto=np.zeros(len(pos));aim=np.repeat(centro[None],len(pos),axis=0)
 pares=['']*len(pos)
 for otro,b in vecinos:
  a=np.array(otro['centro']);r2=dist(a-pos)
  f2=unidad(a-pos)
  alfa=np.sum(f2*u,axis=1)
  grupo=(np.sum(f2*f,axis=1)>.55)&(r2<53)&(r2>ds*.72)&(abs(alfa)>.29)&ve(verde,a)
  t=grupo*(2.5*np.exp(-((abs(alfa)-.57)/.24)**2)-np.maximum(0,(r2-28)/15))
  t*=np.where(otro['tipo'][0]!=j[0],1.32,.68)
  use=(t>manto)&(t>.7)
  aim[use]=centro+np.sign(alfa[use,None])*u[use]*ds[use,None]*.188
  for i in np.flatnonzero(use):pares[i]=otro['ref']
  manto=np.maximum(manto,t)
 # Si hay una verja o una pila de leña inmediata, comprobar también la visual al portal.
 obst=sh.STRtree(arte)
 limpio=ve(obst,p)
 despejado=margen(pared,sh.linestrings(np.stack([pos,.71*pos+.29*centro],axis=1)))
 bonito=31-6*int(acento)+(num%4-2)*5
 precio=llegadas.sum(1)*1.61+limpio*.91+np.minimum(despejado,4)*.39+np.clip(w,0,4)*.15+1.61*manto
 precio-=abs(np.abs(ang)-bonito)*.031+abs(ds-radio*(.73 if acento else 1))*.29+dt*7
 precio-=np.maximum(0,(4-llegadas.sum(1)))*2.5
 precio-=np.minimum(sh.distance(sh.LineString(d['acceso']),puntos),7)*.10
 precio-=np.maximum(abs(g-d['y'])-.55,0)*.62
 assert mask.any(),(loc,m.max(),w.max(),dt.min(),llegadas.sum(1).max(),d['y'])
 i=np.argmax(np.where(mask,precio,-1e9))
 meta=aim[i];fe=[pos[i,0],g[i],pos[i,1]]
 at=[meta[0],d['y']+(2.98 if j=='s201'else 2.25),meta[1]]
 vid=f'V{num:02d}'
 dat=dict(id=vid,ref=d['ref'],sector=loc,vecina=pares[i],ground=g[i],support=0.,geo=m[i],vegetacion=w[i],clear=min(m[i],w[i]),desnivel=dt[i],distancia=ds[i],lateral=ang[i],rayos=int(llegadas[i].sum()),portal=bool(limpio[i]))
 titulo=d['localidad']+' · '+BARRIO[loc]['titulo']
 print(vid,d['ref'],d['localidad'],pares[i],int(ds[i]),int(ang[i]),dat['rayos'],dat['portal'],flush=True)
 return [vid,titulo,fe,at],dat
def preparar(nativo):
 root=T/nativo;w=cargar_w(nativo)
 reg=read(root/'registro.json')+read(root/'ajustes.json')
 obtener=filas(w,reg);tomas=[];aux=[]
 for k in BARRIO:
  s=Solar(k);plantas=obtener(k)
  datos=[d for d in reg if d['k']==k]
  for d in datos:
   if not d.get('tipo','').startswith('s'):continue
   f,v=encuadre(s,plantas,datos,d,len(aux)+1)
   if v['rayos']<4:
    try:f2,v2=encuadre(s,plantas,datos,d,len(aux)+1,True)
    except AssertionError:pass
    else:
     if v2['rayos']>v['rayos']and v2['distancia']>10.:f,v=f2,v2
   tomas.append(f);aux.append(v)
 assert len(set(d['ref']for d in aux))==len(aux)==47 and {d['sector']for d in aux}==set(POB)
 print('Vecinas en el campo',sum(bool(d['vecina'])for d in aux),'visuales',min(d['rayos']for d in aux))
 save(root/'camaras.json',dict(mundo=code(w.buf),fuente=sha(F/'vistas_b.py'),filas=tomas,datos=aux))
if __name__=='__main__':preparar(sys.argv[1])
