"""Un solo parche continuo en coordenadas mundiales para las dos copias solapadas del satélite y de la máscara."""
from distrito import *
def pintar(i,j,ma,sa):
 X,_,_,Y=ancho(i,j)
 ix,iz=np.meshgrid(X+np.arange(512)+.5,Y-np.arange(512)-.5)
 uv=xy(np.stack([ix,iz],axis=2))
 x,y=uv.transpose(2,0,1)
 g=planta()
 # Doblar el borde de la máscara a ambos lados de la junta entre la calle y la plaza.
 cerca=(x>-37.2)&(x<25.1)&(y>-27.0)&(y<13.9)
 p=sh.points(uv[cerca])
 w=np.zeros(cerca.shape,dtype='B')
 sat=sa[:,:,:3].astype(float);masc=ma[:,:,:3].astype(float)
 def capa(geo,r,t,tono,canal,grado=1,mag=.25):
  a,b=x[cerca],y[cerca]
  periodic=.64*np.cos(.79*a+.36*b)+.43*np.sin(1.03*b-.47*a)+.46*np.cos(1.948*a+.987*b)+.31*np.sin(2.81*b-1.11*a)
  m=sh.distance(geo,p)-mag*periodic
  a0=grado*satura(m,r+t,r)
  act=a0>.045
  alpha=np.where(act,a0,0.)[:,None]
  sat[cerca]+=(np.array(tono)+periodic[:,None]*[3.5,3.4,2.52]-sat[cerca])*alpha
  masc[cerca]+=(np.array(canal)-masc[cerca])*alpha
  w[cerca]=np.maximum(w[cerca],np.where(act,2.+9.*a0,0.).astype('B'))
 # Bordes irregulares de césped, desgastados antes de entrar en la plaza. No cubrir los topes.
 coberturas=[sh.Point(p['x'],p['y'])for p in plantas()if not p['alto']]
 masas=sh.union_all(coberturas+[eje([[-6.89,-21.6],[-7.44,-17.35]]),eje([[1.1,-17.39],[4.2,-17.34],[9.46,-18.54],[15.2,-17.19]]),
   eje([[-16.1,10.28],[-12.6,10.13]]),eje([[5.12,10.31],[9.3,9.73]]),
   eje([[-27.19,-14.22],[-25.51,-12.1],[-24.55,-15.73],[-26.75,-17.49]])])
 capa(masas,.82,2.42,[52,58,32],[32,170,36],.94,.39)
 # Lograr que el jugador siga la senda hasta el lateral del quiosco por tierra pisada.
 capa(eje([[-32.32,-15.46],[-33.27,-16.60],[-35.85,-16.11],[-37.33,-16.84]]),.55,.92,[80,73,55],[7,10,3],.95,.25)
 capa(eje([[-13.55,9.67],[-15.04,9.24],[-17.42,8.98],[-20.07,8.35]]),.31,1.04,[75,69,55],[10,14,2],.80,.24)
 capa(g['losa'],.26,1.06,[85,80,68],[0,0,0],1.,.165)
 capa(g['rodada'],.21,.81,[64,62,54],[0,0,0],1.,.103)
 # Bajo el estribo del andén y bajo las raíces de los parterres sobre murete.
 capa(eje([[-4.31,-22.38],[-4.31,-24.99]]),1.11,.8,[75,68,51],[0,0,0],1.,.067)
 capa(g['tierras'].buffer(-.27),.06,.62,[57,56,33],[14,52,9],.78,.13)
 # Exclusión a partir de las piezas reales. Nada en el interior ni bajo la vía o el andén.
 d=inventario()
 mantener=sh.union_all([d[q]['geo'].buffer(-.29)for q in (19401522,19401527)]+[v['vis'] for v in d.values() if v['tipo']=='vias']+
  [sh.box(-18.2,-5.62,18.19,6.17),sh.box(-2.87,-28,9.92,-22.13)])
 nope=sh.intersects(mantener,p)
 a0=w[cerca]
 a0[nope]=0;w[cerca]=a0
 # Conservar también píxeles desactivados dentro de cada bloque BC1/3.
 assert not np.any(w[~cerca])
 return np.uint8(np.clip(np.rint(masc),0,255)),np.uint8(np.clip(np.rint(sat),0,255)),w,x,y
def componer(i,j):
 orig={};datos={};meta={}
 for t in 'ms':
  n,b=inputs()[i,j,t]
  tipo,off,header,mips=extraer(b)
  orig[t]=n,b,tipo,mips
  datos[t]=decode(mips[0],tipo)
  assert datos[t].shape==(512,512,4)
 M,S,w,x,y=pintar(i,j,datos['m'],datos['s'])
 sal={};uso=sh.contains_xy(planta()['losa'].buffer(-.32),x,y)
 for t,dst in zip('ms',[M,S]):
  n,b,tipo,mips=orig[t]
  res={};peso=w.copy()
  for a in range(5):
   before=datos[t] if not a else decode(mips[a],tipo)
   if not a:goal=dst
   else:
    q=1<<a;r=512//q
    delta=dif0.reshape(r,q,r,q,3).sum((1,3),dtype='i')/(q*q)
    goal=np.uint8(np.rint(np.clip(before[:,:,:3]+delta,0,255)))
    peso=peso.reshape(r,2,r,2).max((1,3))
    peso=np.where((abs(delta).max(2)>=1.92),peso,0).astype('B')
   salida,post,cambios=empaquetar(mips[a][3],tipo,before,goal,peso)
   res[a]=salida
   if not a:
    nivel=post
    dif0=post[:,:,:3].astype(np.int16)-before[:,:,:3]
  final=ensamblar(b,res,nivel)
  assert final!=b
  te,_,_,ms=extraer(final)
  prueba=decode(ms[0],te)
  assert np.array_equal(prueba,nivel) and not dif0[w==0].any()
  assert np.array_equal(datos[t][:,:,3],prueba[:,:,3])
  xx=dif0.any(2)
  meta[n]=dict(antes=code(b),despues=code(final),pixeles=int(xx.sum()),limites=[x[xx].min(),y[xx].min(),x[xx].max(),y[xx].max()],
    exterior=int(xx[w==0].sum()),bajo=[np.round(np.percentile(u[uso][:,1],[10,50,95,100]),2)for u in (datos[t],prueba)])
  print(n,meta[n]['pixeles'],meta[n]['bajo'],flush=True)
  sal[n]=(final,code(b))
 return sal,meta
def crear(root):
 sal={};meta={}
 for i in [22,23]:
  data,info=componer(i,5)
  sal.update(data);meta.update(info)
 test=ctx['contrastar'](sal)
 assert test==10
 for n,(b,_)in sal.items():put(root/'capas'/n,b)
 save(root/'capas.json',dict(antes=MAP,union=test,capas=meta))
 print('Relectura de solapes',test,flush=True)
if __name__=='__main__':crear(Z/sys.argv[1])
