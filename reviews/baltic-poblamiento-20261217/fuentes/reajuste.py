from detalles import *
from contactos import geometria
from lotes import indices_malla
def bancos(q):
 # Frente y trasera de las rampas del granero, sin cerrar la avenida de entrada.
 if q.k=='barn_wood2':
  return [rect(q.rel(-.1,s*14.),q.a,3.8,7.8)for s in (-1,1)]
 if q.k=='village_store':return [rect(q.rel(1.185,-7.),q.a,1.8,3.)]
 if q.k=='rail_station_small':return [rect(q.rel(-11.,3.55),q.a,6.6,3.0)]
 if q.k=='boat_small1':return [sh.LineString([q.p,[2998.2,8605.2]]).buffer(1.52)]
 if q.ref=='U-a1':return [sh.LineString([q.p,[3006.,8614.]]).buffer(1.83)]
 return []
def conjunto_rapido(k,nueva,anterior,caminos):
 locs='UP'if k=='U'else k
 ob,pie,ii,es,esc,rad=bases(k)
 base=dict(np.load(ORIG/('traslado'+k+'.npz')))
 fix=ob.copy()
 id0=np.searchsorted(ii,base['keys'])
 assert np.array_equal(ii[id0],base['keys'])and np.array_equal(ob[id0],base['antes'])
 fix[id0]=base['despues']
 antmat=pies(fix)
 pos=xz(antmat).copy()
 bajos=read(ORIG/'ramasA.json')[k]
 selec={int(x) for x in bajos}
 # Cambios puntuales junto al varadero y margen del embarque.
 if k=='U':selec.update([1614438])
 if k=='M':selec.update([2357424])
 geo=[[]for j in range(6)]
 for loc in locs:
  for a,b in zip(geo,zonas(loc,nueva,caminos)):a.extend(b)
 for q in nueva:
  if q.loc in locs:geo[3].extend(bancos(q))
 # No rehacer los desplazamientos que quedaron bien en las fotos.
 frentes=Proximidad(geo)
 flag=frentes.distancias(pos)-rad[:,:6]
 faltan=np.flatnonzero(np.any(flag<-.004,axis=1))
 for i in faltan:
  if es[i]['tipo']=='carrizo'and min(flag[i,[0,1,2,4,5]])>0:continue
  selec.add(int(ii[i]))
 print(k,'detectados',len(selec),'añadidos',sorted(selec-set(map(int,bajos)))[:24],flush=True)
 a0=np.searchsorted(ii,sorted(selec))
 assert np.array_equal(ii[a0],sorted(selec))
 return ob,pie,ii,es,esc,rad,fix,pos,base,id0,frentes,a0
def corregir(k,nueva,anterior,h,caminos):
 ob,pie,ii,es,esc,rad,fix,pos,base,id0,frentes,sel=conjunto_rapido(k,nueva,anterior,caminos)
 locs='UP'if k=='U'else k
 rutas=list(bandas(locs))
 ejes=Proximidad([[l.buffer(r)]for _,l,r in rutas])
 origen=pos.copy()
 calidad=calidades(origen)
 sec=Proximidad([[g for loc in locs for n,g in reservas_vias(loc)]])
 x0,z0,x1,z1=STUDY[k]
 sel=sorted(sel,key=lambda i:(-calidad[i],-rad[i,:6].max(),int(ii[i])))
 pendientes=set(sel)
 ec=[];hist=[]
 for i in sel:
  xz0=origen[i];ci=calidad[i];encontrado=None
  rvis=rad[i,0]
  especie=es[i]['tipo']
  chico=especie in ('matorral','carrizo','tronco')
  reglas=rad[i,:6].copy()
  for a,b,n in [(.65,5.,68),(4.5,10.,89),(9.,21.,110),(19.,35.,130),(30.,60.,148),(54.,100.,180)]:
   t=np.arange(n)*2.39996323+(int(ii[i])*1.4517)%(2*np.pi)
   d=np.sqrt(np.linspace(a*a,b*b,n))
   pts=xz0+np.stack([np.cos(t),np.sin(t)],1)*d[:,None]
   pts=pts[(pts[:,0]>x0+20)&(pts[:,0]<x1-20)&(pts[:,1]>z0+20)&(pts[:,1]<z1-20)]
   if len(pts)==0:continue
   ok=(calidades(pts)==ci)&(coords(h,pts)> (1.55 if ci==0 else .92))
   pts=pts[ok]
   if len(pts)==0:continue
   tmp=frentes.distancias(pts)-reglas
   pts=pts[np.all(tmp>=.13,axis=1)]
   if len(pts)==0:continue
   dst=sec.distancias(pts)[:,0]
   gap=ejes.distancias(pts).min(1)
   pts=pts[(dst>=max(.18,rad[i,3]))&(gap>rvis+.31)]
   if len(pts)==0:continue
   dy=abs(coords(h,pts)-coords(h,xz0))
   zt=coords(h,pts[:,None,:]+matriz([[-1,-1],[1,-1],[1,1],[-1,1]])*max(.7,min(4.,rad[i,6])))
   coste=norm(pts-xz0)+dy*3.+np.ptp(zt,axis=1)*4.0
   for j in np.argsort(coste):
    p=pts[j]
    d=norm(pos-p)
    mal=False
    for v in np.flatnonzero(d<6.):
     if v in pendientes:continue
     dis=max((rad[v,6]+rad[i,6])*.82,.64 if chico else 1.02)
     if not chico and es[v]['tipo']in ('frondosa','conifera'):dis=max(dis,min(4.5,.57*(rad[i,4]+rad[v,4])))
     if d[v]<dis:mal=True;break
    if mal:continue
    if np.min(coords(h,np.linspace(xz0,p,1+max(2,math.ceil(norm(xz0-p)/1.5)))))<=.85:continue
    if np.ptp(zt[j])>1.3:continue
    encontrado=p;break
   if encontrado is not None:break
  if encontrado is None:
   ec.append((int(ii[i]),int(ci),especie,int(ob[i]['ids'])))
   continue
  pos[i]=encontrado
  pendientes.remove(i)
  hist.append(dict(indice=int(ii[i]),id=int(ob[i]['ids']),modelo=es[i]['modelo'],antes=xz0,ahora=pos[i],metros=norm(xz0-pos[i])))
 if ec:print('no resueltos',ec[:15])
 assert not ec
 i=np.array(sel,dtype='i')
 fix['matrix'][i,9]+=pos[i,0]-origen[i,0]
 fix['matrix'][i,11]+=pos[i,1]-origen[i,1]
 fix['matrix'][i,10]+=coords(h,pos[i])-pies(fix[i])[:,1]
 assert np.max(norm(xz(pies(fix[i]))-pos[i]))<.002
 assert np.array_equal(calidades(xz(pies(fix[i]))),calidad[i])
 ix=np.flatnonzero(fix!=ob)
 print(k,'ajustados',len(i),'entre',np.round(np.percentile(norm(pos[i]-origen[i]),[0,50,100]),1),'cambio neto',len(ix)-len(id0),flush=True)
 data=dict(keys=ii[ix],antes=ob[ix],despues=fix[ix],traslado=norm(xz(pies(fix[ix]))-xz(pie[ix]))>.01,ant=pie[ix],fin=pies(fix[ix]))
 return data,hist
def repasar(nueva=None):
 if nueva is None:nueva=cambios()
 anterior=conjunto_previo()
 criterio(nueva)
 h,g=firme()
 caminos=read(D0/'nuevo_paso.json')
 assert not caminos['incidencias'] and len(caminos['exteriores'])==172
 hist={}
 for k in 'MBU':
  data,hist[k]=corregir(k,nueva,anterior,h,caminos['exteriores'])
  np.savez(D0/('traslado'+k+'.npz'),**data)
 (D0/'replanteo_final.json').write_bytes(enc(hist))
 (D0/'piezas.json').write_bytes(enc([asdict(q) for q in nueva]))
if __name__=='__main__':repasar()
