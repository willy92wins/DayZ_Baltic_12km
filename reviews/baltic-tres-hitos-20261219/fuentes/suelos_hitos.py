"""Material de terreno y satélite coherentes en las copias superpuestas. Ninguna franja nueva de costa."""
from arbolado import *
import distrito as dis
extraer,empaquetar,ensamblar,decode,ancho=dis.extraer,dis.empaquetar,dis.ensamblar,dis.decode,dis.ancho
@lru_cache(1)
def inputs():
 archivos={};ta=table(PRIV/PBO)[1]
 with (PRIV/PBO).open('rb') as f:
  for i,j in [(7,8),(7,9),(8,8),(8,9),(14,10),(14,11),(15,10),(15,11)]:
   for t,e in [('m','lca'),('s','lco')]:
    p='data/layers/%s_%03d_%03d_%s.paa'%(t,i,j,e)
    archivos[i,j,t]=p,get(f,ta[p])
 return archivos
def sat(a):
 q=np.clip(a,0.,1.);return q*q*(3.-2*q)
@lru_cache(None)
def trazados(k):
 m=ubicar(k);v=calles(k);prohibido=sh.union_all([q['vis'].buffer(.14)for s,q in v.items()if q['tipo']in ('vivienda','negocio','tren','barca','taller','servicio','calle','agua','anexo')and s not in PROP[k]])
 pisada=perimetro(k,m)
 bandas=bordes(k,m)
 return prohibido,pisada,rutas(k),[sh.LineString(q)for q in bandas.values()]
def pintar(i,j,ma,sa):
 X,_,_,Y=ancho(i,j)
 x,y=np.meshgrid(X+np.arange(512)+.5,Y-np.arange(512)-.5)
 pinza=np.stack([x,y],2)
 w=np.zeros(x.shape,'B');test=np.zeros_like(w,bool)
 satel=sa[:,:,:3].astype(float);masc=ma[:,:,:3].astype(float)
 mascaras={}
 for k in IDS:
  if not sh.Point(centro(k)).distance(sh.box(*ancho(i,j)))<55:continue
  # El mismo ruido en coordenadas mundiales para cualquier tesela.
  muro,casa0,rutas0,bocas=trazados(k)
  cerca=(abs(x-centro(k)[0])<45)&(abs(y-centro(k)[1])<42)
  if not cerca.any():continue
  a=x[cerca];b=y[cerca];p=sh.points(a,b)
  var=.57*np.sin(.93*a+.56*b)+.43*np.sin(1.09*b-.43*a)+.48*np.cos(1.78*a+1.153*b)+.30*np.sin(2.42*b-1.42*a)
  lento=.43*np.sin(.22*a+.19*b)+.31*np.cos(.17*a-.23*b)+.35*np.sin(.34*b-.18*a)
  veto=sh.intersects(muro,p)|fijo()[2047-np.round(b/6).astype(int),np.round(a/6).astype(int)]
  if k=='U01':veto|=(rasante(pinza[cerca])<1.735)
  maxi=sh.distance(casa0,p)
  if k=='U02':veto|=sh.dwithin(senda(),p,1.3)
  # El desgaste se desvanece antes del recorte de trabajo y respeta los caminos que ya existían.
  limite=sat((20-maxi)/5)
  if k=='U02':limite=sat((27-maxi)/5)
  if k=='U01':limite=sat((15-maxi)/5)
  wt=0.*a
  def pintar_zona(geo,radio,taper,tono,canal,grado=1,mag=.25,duro=False):
   nonlocal wt
   d=sh.distance(geo,p)
   m=d-mag*(var+.68*lento)*(sat(d/1.3)if duro else 1.)
   u=grado*sat((radio+taper-m)/taper)
   if not duro:u*=limite
   u=np.where(veto|(u<.045),0.,u)
   alpha=u[:,None]
   ruido=var[:,None]*[3.8,3.55,2.4]+lento[:,None]*[4.2,3.48,2.22]
   satel[cerca]+=(np.array(tono)+ruido-satel[cerca])*alpha
   masc[cerca]+=(np.array(canal)-masc[cerca])*alpha
   wt=np.maximum(wt,u)
  if k=='B01':
   # Rastro de tierra en la entrada, no una plataforma rectangular hasta la calle.
   pintar_zona(curva([[5701.9,8138.2],[5700.5,8135.4],[5700.5,8127.4]]),.93,2.5,[72,67,48],[18,26,13],.88,.5)
   pintar_zona(curva([[5709.5,8120.3],[5717.5,8117.8],[5724.,8118.9],[5729,8119.6]]),1.2,2.5,[80,74,60],[6,9,3],.93,.35)
   pintar_zona(sh.LineString([[5706,8154.1],[5732.3,8155.65]]),.47,2.6,[57,62,34],[28,158,36],.69,.75)
   tierra=[84,76,53]
  elif k=='U01':
   # Bifurcación desde el varadero y rastro de arena seca. La orilla queda intacta.
   pintar_zona(curva([[3008,8599.85],[3026.9,8609.05],[3035.9,8611.8],[3049.6,8612.76]]),.7,2.9,[87,79,56],[9,16,5],.77,.5)
   pintar_zona(sh.LineString([[3049.58,8583.10],[3049.35,8585.17]]),.53,2.45,[66,66,34],[15,153,29],.64,.58)
   tierra=[90,81,59]
  else:
   # Ensanchar la explanada industrial por el lado del edificio. Rodadas en la zona de maniobra.
   pintar_zona(curva([[3141.6,8795.22],[3152,8793.5],[3162,8796.9],[3162,8813],[3156,8827],[3143.05,8830]]),3.7,4.3,[76,71,59],[6,8,2],.97,.49)
   pintar_zona(sh.box(3144,8799.3,3166,8825.3),1.24,2.8,[75,71,58],[4,4,0],.99,.43)
   pintar_zona(patio(),.24,1.02,[82,76,63],[1,1,1],.86,.13)
   rb=sh.LineString(LOTES[k]['giro_camion']['linea'])
   for signo in [-1,1]:pintar_zona(rb.offset_curve(.91*signo),.13,.53,[61,57,51],[1,0,1],.7,.105)
   tierra=[81,75,60]
  for nombre,(r,l)in rutas0.items():
   if nombre=='Acceso al golfo':continue
   factor=.64 if nombre in ('Linde','Trasera')else .94
   pintar_zona(l,r*.64,.91,tierra,[5,9,2],factor,.24)
   if factor>.9:pintar_zona(l,r*.37,.55,np.array(tierra)+[2,2,2],[2,5,1],.64,.1)
  base0=casa0.buffer(-.21)
  pintar_zona(base0,.64,1.64,[72,68,53]if k!='U02'else [70,66,55],[0,0,0],1.,.46,True)
  for s in bocas:pintar_zona(s,.8,1.7,tierra,[0,0,0],1.,.22,True)
  assert (wt[veto]==0).all() and (wt[sh.contains(casa0.buffer(-.45),p)]>.99).all(),k
  w[cerca]=np.maximum(w[cerca],np.where(wt>0,1+np.rint(wt*11),0).astype('B'))
  mascara=np.zeros_like(w,bool)
  mascara[cerca]=sh.contains(casa0.buffer(-.45),p)
  mascaras[k]=mascara;test|=mascara
  # Cada bloque BC comparte su paleta. Admitir en el perímetro sólo el ajuste de cuantización mínimo
  # de los píxeles secos del mismo bloque, con objetivo idéntico al original.
  bloques=mascara.reshape(128,4,128,4).any((1,3)).repeat(4,0).repeat(4,1)
  if k=='U01':
   borde=bloques[cerca]&(w[cerca]==0)&~veto
   a0=w[cerca]
   a0[borde]=1
   w[cerca]=a0
   assert not w[cerca][veto].any()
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
 for i,j in sorted({(x,y)for x,y,t in inputs()}):
  data,info=componer(i,j)
  sal.update(data);meta.update(info)
 dis.ctx['paa']=inputs
 test=dis.ctx['contrastar'](sal)
 assert test==80
 for n,(b,_)in sal.items():put(root/'capas'/n,b)
 save(root/'capas.json',dict(antes=MAP,union=test,capas=meta))
 print('Relectura de solapes',test,flush=True)
if __name__=='__main__':preparar(Z/sys.argv[1])
