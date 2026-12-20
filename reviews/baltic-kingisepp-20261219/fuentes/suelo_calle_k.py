"""Kingisepp. Firme usado entre hierba, satélite y suelo. Comprobación de las teselas adyacentes."""
from lote_k import *
from pisos_k import senda,suelo_metro,calle
import shapely as sh
import distrito as dis
extraer,empaquetar,ensamblar,decode,ancho=dis.extraer,dis.empaquetar,dis.ensamblar,dis.decode,dis.ancho
@lru_cache(1)
def inputs():
 archivos={};ta=table(PRIV/PBO)[1]
 with (PRIV/PBO).open('rb') as f:
   for i in range(8,12):
    for j in range(12,16):
     for t,e in [('m','lca'),('s','lco')]:
      n='data/layers/%s_%03d_%03d_%s.paa'%(t,i,j,e)
      archivos[i,j,t]=n,get(f,ta[n])
 return archivos
def sat(a):
 q=np.clip(a,0.,1.);return q*q*(3.-2*q)
def huella(k,*limits):
 return sh.union_all([sh.Polygon(calle(k,sh.get_coordinates(sh.box(*a))))for a in limits]+[suelo_metro(k)])
@lru_cache(1)
def usos():
 a=huella('K01',(-12.13,-6.27,12.13,6.27),(-6.,-9.62,5.32,-6.13),(-18.78,-1.92,-11.99,1.92),(-2.51,6.17,2.51,10.66))
 b=huella('K02',(-12.3,-5.45,12.3,5.95),(-1.86,5.91,1.86,9.44),(-23.76,-1.95,23.76,1.95))
 rutas=[(sh.LineString(senda()).simplify(.026),1.69)]
 for k,sub in ramales().items():
  for pts,w in sub:
   rutas.append((sh.LineString(calle(ADIC[k],pts)if k in ADIC else pts),.82*w))
 return a,b,rutas
def pintar(i,j,ma,sa):
 X,_,_,Y=ancho(i,j)
 x,y=np.meshgrid(X+np.arange(512)+.5,Y-np.arange(512)-.5)
 pinza=np.stack([x,y],2)
 w=np.zeros(x.shape,'B');test=np.zeros_like(w,bool)
 satel=sa[:,:,:3].astype(float);masc=ma[:,:,:3].astype(float)
 mascaras={}
 cerca=(x>3622)&(x<3985)&(y>6820)&(y<6909)
 if cerca.any():
  a=x[cerca];b=y[cerca];p=sh.points(a,b)
  var=.57*np.sin(.93*a+.56*b)+.43*np.sin(1.09*b-.43*a)+.48*np.cos(1.78*a+1.153*b)+.30*np.sin(2.42*b-1.42*a)
  lento=.43*np.sin(.22*a+.19*b)+.31*np.cos(.17*a-.23*b)+.35*np.sin(.34*b-.18*a)
  veto=cota(pinza[cerca])<1.6
  wt=0.*a
  def pintar_zona(geo,radio,taper,tono,canal,grado=1,mag=.25,duro=False):
   nonlocal wt
   d=sh.distance(geo,p)
   m=d-mag*(var+.68*lento)*(sat(d/1.3)if duro else sat(d*.76))
   u=grado*sat((radio+taper-m)/taper)
   u=np.where(veto|(u<.045),0.,u)
   alpha=u[:,None]
   ruido=var[:,None]*[3.8,3.55,2.4]+lento[:,None]*[4.2,3.48,2.22]
   satel[cerca]+=(np.array(tono)+ruido-satel[cerca])*alpha
   masc[cerca]+=(np.array(canal)-masc[cerca])*alpha
   wt=np.maximum(wt,u)
  mer,nave,rutas=usos()
  for j0,(ruta,r)in enumerate(rutas):
   pintar_zona(ruta,r,1.64,[79,71,55],[1,1,1],1.,.42)
   if not j0:
    for sgn in [-1,1]:pintar_zona(ruta.offset_curve(sgn*.78),.12,.54,[65,60,48],[0,0,0],.72,.085)
  for k,o in [('mercado',mer),('muelle',nave)]:
   pintar_zona(o,.75,1.63,[74,69,59],[0,0,0],1.,.34,True)
   q=np.zeros_like(w,bool)
   q[cerca]=sh.contains(o.buffer(-.24),p)
   mascaras[k]=q
  u=np.zeros_like(w,bool)
  u[cerca]=sh.dwithin(rutas[0][0],p,1.03)
  mascaras['senda']=u
  for q in mascaras.values():test|=q
  w[cerca]=np.where(wt>0,1+np.rint(wt*11),0).astype('B')
  # Se mantiene el objetivo de RGB original de la orla seca del bloque BC.
  bloques=test.reshape(128,4,128,4).any((1,3)).repeat(4,0).repeat(4,1)
  a0=w[cerca]
  a0[bloques[cerca]&(a0==0)&~veto]=1
  w[cerca]=a0
  assert not w[cerca][veto].any() and np.min(w[test])>=10
 return np.uint8(np.rint(masc).clip(0,255)),np.uint8(np.rint(satel).clip(0,255)),w,x,y,test,mascaras
def componer(i,j):
 orig={};datos={};meta={}
 for t in 'ms':
  n,b=inputs()[i,j,t]
  tipo,off,header,mips=extraer(b)
  orig[t]=n,b,tipo,mips
  datos[t]=decode(mips[0],tipo)
  assert datos[t].shape==(512,512,4)
 M,S,w,x,y,uso,mascaras=pintar(i,j,datos['m'],datos['s'])
 if not w.any():return {},{}
 sal={}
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
  if final==b:continue
  te,_,_,ms=extraer(final)
  prueba=decode(ms[0],te)
  assert np.array_equal(prueba,nivel) and not dif0[w==0].any()
  assert np.array_equal(datos[t][:,:,3],prueba[:,:,3])
  xx=dif0.any(2)
  interior={k:dict(n=int(q.sum()),maximoRGB=prueba[q,:3].max(axis=0).tolist(),porcentaje95=np.quantile(prueba[q,:3],.95,axis=0).tolist())for k,q in mascaras.items()if q.any()}
  meta[n]=dict(antes=code(b),despues=code(final),pixeles=int(xx.sum()),limites=[x[xx].min(),y[xx].min(),x[xx].max(),y[xx].max()],exterior=int(xx[w==0].sum()),interior=interior)
  print(n,meta[n]['pixeles'],[(k,v['maximoRGB'])for k,v in interior.items()]if t=='m'else '',flush=True)
  sal[n]=(final,code(b))
 return sal,meta
def preparar(root):
 sal={};meta={}
 for i,j in [(9,13),(9,14),(10,13),(10,14)]:
  data,info=componer(i,j)
  sal.update(data);meta.update(info)
 dis.ctx['paa']=inputs
 test=dis.ctx['contrastar'](sal)
 assert test==240 and len(sal)==8
 for n,(b,_)in sal.items():put(root/'capas'/n,b)
 save(root/'capas.json',dict(antes=MAP,union=test,capas=meta))
 print('Relectura de solapes',test,flush=True)
if __name__=='__main__':preparar(Z/sys.argv[1])
