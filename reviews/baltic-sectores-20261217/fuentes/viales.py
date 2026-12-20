from territorio_sector import *
ini=W.parents[2]
src1=ini/'tests/regional_foundation_roads_v6/reference.npz'
src2=ini/'evidence/regional-foundation-v1/road-grade-chains-v6.json'
ps=np.load(src1)['xy'];c=read(src2)['chains']
ejes={i:ps[ix]for i,ix in enumerate(c)if len(ix)>=2 and cum(ps[ix])[-1]>.10}
def intervalos(values):
 return np.flatnonzero(np.diff(np.r_[False,values,False].astype('i'))).reshape(-1,2)
@lru_cache(1)
def fisico():
 return np.vstack([np.load(F/'firmes.npy'),np.load(V/'rueda04.npy')])
@lru_cache(1)
def obras():
 polys=sh.polygons(fisico()[:,:,::2])
 return sh.STRtree(polys)
def tramovia():
 return [np.array(x['p'])for x in viario]+[np.array(t['points'])[:,::2] for t in read(F/'carreteras.json')]
def datos():
 zona=np.load(C/'zonas2.npz')
 agua2=zona['agua'];tren2=zona['tren']
 km={};vias={};pav=[];setos=[];rail=[];cortes=[];ext=[];perfil=[]
 for i,p in ejes.items():
  g=equi(p,.8)
  pav.append(g);vias[i]=(sum(k.shape[0]for k in pav[:-1]),len(g),cum(g)[-1])
 t=np.vstack(pav)
 fk=obras(); ix,d=fk.query_nearest(sh.points(t),return_distance=True,max_distance=60,all_matches=False)
 dist=np.full(len(t),99.)
 dist[ix[0]]=d
 model=read(F/'paradas.json')
 a,b=grid(*t.T);u=celda(*t.T)
 q=altura(*t.T);enagua=agua2[a,b]
 pasto=musgo[u].astype(int).sum(1)>120
 tons=Counter()
 for i,(l,k,L)in vias.items():
  a1=slice(l,l+k);r=t[a1];st=cum(r);suelo=q[a1];carre=dist[a1];we=enagua[a1];pinta=pasto[a1]
  rail=tren2[a[a1],b[a1]]
  aux=carre>8.
  inside=np.minimum(st,L-st)>3
  unc=rail&aux
  grad=abs(np.gradient(suelo,st)) if k>2 else np.zeros(k)
  dmin=min(carre[0],carre[-1])
  for nombre,mask in {'pintada':np.ones(k,bool),'coincide':~aux,'paralela':aux&(carre<=25),'sola':carre>25,'via':unc,'sobreagua':aux&we,'pendiente_alta':aux&~we&(grad>.13),'clara':aux&~we&~pinta,'verde':aux&~we&pinta}.items():
   tons[nombre]+=float(mask.mean()*L)
  for cc,name,a2 in [(cortes,'agua',we&aux),(cortes,'tren',unc),(cortes,'rampa',aux&~we&(grad>.13)),(perfil,'grava',aux&~we&~unc)]:
   for l0,r0 in intervalos(a2):
    if (r0-l0<2 and name=='rampa')or (name=='grava'and st[r0-1]-st[l0]<40):continue
    pt=r[(l0+r0-1)//2];cc.append(dict(eje=i,tipo=name,inicio=st[l0],fin=st[r0-1],longitud=st[r0-1]-st[l0],centro=pt,sector=sector(*pt)+1,dist_vial=carre[(l0+r0-1)//2],pendiente=grad[l0:r0].max(),humedal=bool(hum[celda(*pt)])))
  for j in [0,-1]:
   if carre[j]>8:
    dst=min(float(sh.distance(sh.Point(r[j]),sh.LineString(o)))for key,o in ejes.items() if key!=i)
    if dst>5:ext.append(dict(eje=i,extremo=j,centro=r[j],firme=carre[j],otro=dst,agua=agua[celda(*r[j])],tren=tren[celda(*r[j])],longitud=L))
  km[i]=dict(distancia=L,sola=aux.mean()*L,agua=int((we&aux).sum()),tren=int(unc.sum()),limpio=int((aux&~we&~unc&~pinta).sum()),extremos=carre[[0,-1]].round(2))
 print('TOTAL',len(km),dict(tons),flush=True)
 doc=dict(puntos=sha(src1),cadenas=sha(src2),margen=8,paso=.8,tramos=km,excepciones=cortes,extremos=ext,perfil=perfil,metros=dict(tons))
 save(E/'ejes_v6.json',doc)
 print('extremos',len(ext),'excep',len(cortes),Counter(e['tipo']for e in cortes),'perfiles',len(perfil),flush=True)
 im=vista(mapa(),1400);dr=ImageDraw.Draw(im);q=12288/im.width
 for i,p in ejes.items():
  coords=((p*[1,-1]+[0,12288])/q).reshape(-1).tolist()
  dr.line(coords,'#4e1b06',3)
  dr.line(coords,'#ffb05d',1)
  if km[i]['sola']>185:
   x,y=coords[len(coords)//4*2:len(coords)//4*2+2];rotulo(dr,x,y,str(i),'#ffd085',12)
 for group,color in [(cortes,None),(ext,'#57fc8a')]:
  for e in group:
   x,y=e['centro']*[1,-1]/q+[0,im.height]
   col=color or {'tren':'#f04c3f','agua':'#36ecee','rampa':'#f8e6a3'}[e['tipo']]
   dr.ellipse([x-3,y-3,x+3,y+3],col,outline='#122020')
 im.save(D/'trazas.jpg',quality=95)
if __name__=='__main__':datos()
