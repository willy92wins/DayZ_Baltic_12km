from reducir_vuelta import principal as unido
from pliussa_alto import *
from revisar_cauces import fundir_vertices,clave
def puntos(v,cuantos):
 return (v[:,0:1]+(v[:,1:]-v[:,0:1])*np.linspace(0,1,cuantos)[None,:,None]).reshape(-1,3)
def arcos(q):
 u=np.array(sh.simplify(sh.LineString(q),.12).coords);v=unit(np.diff(u,axis=0))
 angle=np.degrees(np.arccos(np.clip(np.sum(v[1:]*v[:-1],1),-1.,1.)))
 return dict(angulo_max=angle.max(),recta_max=leng(np.diff(u,axis=0)).max(),vertices=len(u),punto=u[1:-1][np.argmax(angle)])
def ensayar(tag='vuelta'):
 root=D/tag;o=Vuelta();t=np.load(root/'altura_prueba.npy');meta=read(root/'wrp.json')
 assert meta['alturas']==code(t.tobytes())==read(root/'fuentes.json')['control']['alturas']
 with np.load(root/'Pliussa-lectura.npz')as u:
  capas={k:fundir_vertices(u[k])for k in u.files}
 r=capas['gravaV'];a=capas['vista'];hid=capas['agua']
 assert clave(r)==clave(capas['grava']) and unido(r)[0].all()
 assert unido(a)[0].all()and unido(hid)[0].all()
 s,d,z,zh,bed=leer(o,t,a,hid,r,.04)
 out=dict(longitud=o.L,secciones=len(s),muestras_por_seccion=len(d),ids=o.ids,
        nivel_min=o.agua(s).min(),nivel_max=o.agua(s).max(),radio_min=o.radio.min())
 assert np.ptp(o.agua(s))<1.e-6
 for k,l in [('visible',z),('contacto',zh)]:
  mojado=l>0.;w=mojado.sum(0)*.025;cen=l[120]
  cr=(np.diff(mojado.astype(int),axis=0)>0).sum(0)
  assert np.min(w)>1.94 and cen.min()>.205 and min(cr)==max(cr)==1
  lados=[]
  for j in (1,-1):
   b=np.argmax(mojado[::j],0);u=d[::j][b]
   q=o.xyz(s,u)
   cur=arcos(q);lados.append(cur)
   assert cur['angulo_max']<32. and cur['recta_max']<12.,cur
  out[k]=dict(ancho_min=min(w),ancho_mediana=np.median(w),ancho_max=max(w),prof_min=min(cen),prof_max=max(cen),aislados=int(sum(cr>1)),lados=lados)
 p=arista(r);muestra=puntos(p,97);tierra=suelo(muestra[:,::2],t)
 out['canto_seco_m']=min(tierra-muestra[:,1]);assert out['canto_seco_m']>.009
 for k,b in [('vista',a),('agua',hid)]:
  p=arista(b);centros=o.g0[[0,-1],::2];dist=cKDTree(centros).query(p.mean(1)[:,::2])[0]
  assert sum(dist<.0005)==2
  q=puntos(p[dist>.0005],81)
  dep=np.maximum(Plano(r).top(q[:,::2]),suelo(q[:,::2],t))-q[:,1]
  assert min(dep)>.012,(k,min(dep))
  out[k+'_bordes']=dict(muestras=len(q),minimo_tapado=min(dep))
 def pl(n):return Plano(o.conjunto(n,capas[n]))
 v1=pl('vista');v2=pl('agua');g1=pl('gravaV');g2=pl('grava')
 cruces=[]
 for j in (0,-1):
  d0=unit(o.eje(o.sta[j],1));d1=perp(d0)
  ss=np.linspace(-2.,2.,401);dd=np.arange(-2.01,2.01,.0125)
  cc,lat=np.meshgrid(ss,dd)
  q=(o.g0[j,::2]+cc[:,:,None]*d0+lat[:,:,None]*d1).reshape(-1,2)
  tierra=suelo(q,t)
  for n,av,gr in [('vista',v1,g1),('agua',v2,g2)]:
   prof=(av.top(q)-np.maximum(gr.top(q),tierra)).reshape(cc.shape)
   ancho=np.sum(prof>0,0)*.0125
   altura=prof[np.argmin(abs(dd))]
   assert min(altura)>.14 and min(ancho)>1.67 and max(ancho)<3.35,(j,n,min(altura),min(ancho))
   cruces.append(dict(junta=o.g0[j],capa=n,ancho_min=min(ancho),ancho_max=max(ancho),calado=min(altura),secciones=len(ss)))
 out['juntas']=cruces
 rocas={}
 for k,(b,p,archivo)in o.piedra.items():
  g=np.maximum(suelo(p[:,::2],o.prev),o.pl['gravaV'].top(p[:,::2]))
  y=np.maximum(suelo(p[:,::2],t),g1.top(p[:,::2]))
  z=p[:,1]-y
  assert np.max(g-y)<.00001 and z.min()<-.52 and z.max()>.25 and (z>0).mean()>=.2
  assert np.min(leng(o.raw-b[::2]))>3.1
  rocas[k]=dict(id=k,modelo=archivo,entierro=-z.min(),saliente=z.max(),cambio_bajo=min(y-g),visible=np.mean(z>0.))
 out['rocas']=rocas
 cercano=cKDTree(o.raw).query(o.plantas[:,::2])[0]-o.rad
 assert min(cercano)>4.
 out['planta_min']=min(cercano)
 def medir(plane,q):return np.hstack([plane.top(h)for h in np.array_split(q,17)])
 def vista(q,*args):return np.maximum(suelo(q,t),medir(g1,q)),medir(v1,q)
 def anterior(q,*args):
  return np.maximum(suelo(q,o.prev),medir(Plano(o.conjunto('gravaV')),q)),medir(Plano(o.conjunto('vista')),q)
 for suf,m in [('base',anterior),('obra',vista)]:
  o.muestra=m
  croquis(o,5977.,1399.,112.,151.,.125,'Pliussa-'+suf,carpeta=root)
 x,z=np.meshgrid(np.arange(1480,1509),np.arange(330,370));xx=x.ravel();zz=z.ravel()
 e=np.arange(.08,4.,.16);i,j=np.meshgrid(e,e)
 q=np.stack((4.*xx[:,None]+i.ravel(),4.*zz[:,None]+j.ravel()),2).reshape(-1,2)
 mojado=medir(v1,q)>np.maximum(medir(g1,q),suelo(q,t))
 c=np.c_[3071-zz,xx,mojado.reshape(len(xx),-1).any(1).astype(int)]
 if not (root/'dibujo.npz').exists():np.savez_compressed(root/'dibujo.npz',Pliussa=c)
 with np.load(root/'dibujo.npz')as u:assert np.array_equal(u['Pliussa'],c)
 # Contraste directo con las ubicaciones reales, con terreno y material final al metro.
 from color_pliussa import suelo_local
 xx,zz=np.meshgrid(np.arange(5921.5,6036),np.arange(1319.5,1477))
 q=np.c_[xx.ravel(),zz.ravel()]
 a0=Plano(a).top(q)>np.maximum(Plano(r).top(q),suelo(q,t))-.001
 cubierta=np.rint(suelo_local(xx,zz).reshape(-1,3).sum(1)*255)
 out['muestras_material']=dict(en_cauce=sum(a0),altas=sum(cubierta[a0]>45))
 assert sum(a0)==446 and out['muestras_material']['altas']==0
 print(out['visible'],out['contacto'],out['planta_min'],out['muestras_material'])
 save(root/'control_cauces.json',out)
