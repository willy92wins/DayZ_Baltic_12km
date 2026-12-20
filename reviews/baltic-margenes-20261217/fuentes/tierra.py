from capas import *
from paleta import extraer,reunir,mult,autover
from mga import work
# Dos bordes de la unión, esteros del Zhelcha, grava del Saba, junta seca del Kureya y rasante del Tigoda.
# La fracción representa la parte de conífera dentro de la tierra nueva.
bosque={'ZP':.57,'ZS':.68,'ZT':.63,'SA':.29,'SB':.38,'KR':.68,'KO':.52,'TI':.52,'TF':.41,'MG':0.,'VR':.84}
fuerza={'ZP':1.,'ZS':1.,'ZT':.91,'SA':1.,'SB':.69,'KR':1.,'KO':.94,'TI':1.,'TF':.9,'MG':1.,'VR':.57}
def oleos(x,z):
 return (.49*np.sin(.847*x-1.071*z)+.35*np.cos(.438*z+.79*x)+.16*np.sin(1.74*x+1.57*z),
         .5*np.cos(1.29*z+.54*x)+.27*np.cos(.47*x-1.39*z)+.23*np.sin(1.39*x-1.41*z))
def mascara(k,x,z):
 a,b,u,v=centros[k];s,t=oleos(x,z)
 r=np.hypot((x-a)/u,(z-b)/v)
 return 1-fade((r+.096*s-.096*t-.466)/.558)
@lru_cache(12)
def zonas(k):
 x,z,a,b=centros[k];L=2.7*max(a,b)+8.7
 d=mesa(x,z,L,2*int(np.ceil(L/.108))+1)
 if k=='MG':
  return {key:d[key]for key in ('x','z','n','st','dist','wet','h','w','terra')}
 return {key:d[key]for key in ('x','z','n','st','dist','wet','h','terra')}
def afectadas():
 z=defaultdict(list)
 for k,(x,y,a,b) in centros.items():
  for i in range(32):
   for j in range(32):
    if (-64-a*1.35<x-i*384<448+a*1.35) and (-64-b*1.35<12288-y-j*384<448+b*1.35):z[i,j].append(k)
 return z
def capa(i,j):return world+f'/data/layers/m_{i:03}_{j:03}_lca.paa'
def pintar(k,X,Z,old,step):
 x,z,a,b=centros[k]
 d=zonas(k);xy=(np.hypot((X-x)/a,(Z-z)/b)<1.235)
 xx,zz=X[xy],Z[xy];borde=mascara(k,xx,zz)
 if not np.any(borde):return None
 humid=tomar(d,'wet',xx,zz,0)
 dist=tomar(d,'dist',xx,zz)
 elevada=tomar(d,d['h']-d['terra'],xx,zz)
 s,t=oleos(xx,zz)
 o=old[xy]/255.
 if k=='MG':
  # En este bloque DXT la máscara original sólo contenía bosque y prado. Al añadir
  # grava bajo el agua, conservar su proporción media sobre el pie seco ya cubierto.
  profundidad=tomar(d,d['w']-d['h'],xx,zz)
  with np.load(F/'limites.npz')as lim:
   protegido=lim['humedal'][2047-np.rint(zz/6).astype(int),np.rint(xx/6).astype(int)]
  valid=(step==1)&(np.floor(xx/4)==2783)&(np.floor(zz/4)==2181)&~protegido
  influ=valid.astype(float)
  libre=humid
  gap=np.where(libre[:,None],0.,np.array([.754,.212,0.]))
 else:
  # Conservar los puntos de contacto, el canal, la arena inmediata y la cobertura ya natural.
  margen=.21*step+.095
  desvanecer=fade((dist-margen)/(.86+.20*s+.11*t+.23*(step-1)))
  orilla=.801+.157*fade((dist-.72)/1.4)+.065*s+.045*t
  techo=np.clip(orilla,.65,.989)
  fraccion=np.clip(bosque[k]+.134*s-.130*t,.09,.928)
  # Sólo aportar cobertura. Si ya hay bosque o pradera, empalmar en lugar de repintar.
  cnt=o.sum(1)
  cantidad=np.maximum(0.,techo-cnt)
  efecto=1.-.55*fade((elevada-.05)/.18)
  influ=fuerza[k]*desvanecer*efecto*borde
  pintar=np.stack([fraccion,1.-fraccion,np.zeros_like(fraccion)],axis=1)
  gap=o+cantidad[:,None]*pintar
  valid=(~humid)&(dist>margen)&(cnt<.976)&(borde>.009)
  if k=='VR':
   # Matizar la transición de las acículas en la salida. No cubrir con hierba el lecho.
   valid&=dist>.53
  if k in ('TI','ZS','KR'):
   # En el fondo irregular la banda recibe más cobertura de prado.
   enlazar=(.16+.1*s)[:,None]*fade((cnt-.36)/.47)[:,None]
   gap=gap*(1-enlazar)+pintar*gap.sum(1)[:,None]*enlazar
  valid&=(influ>.025)
 gap=np.where(valid[:,None],o+influ[:,None]*(gap-o),o)
 return xy,valid,gap*255.,dist,humid
def nivel(i,j,keys,lev,w,b):
 step=1<<lev
 X,Z=np.meshgrid(i*384-64+(np.arange(w)+.5)*step,12288-j*384+64-(np.arange(w)+.5)*step)
 pre=np.asarray(dds(b,w,w,0xff05))
 assert pre[:,:,3].min()==255
 old=pre[:,:,:3].astype(float);goal=old.copy();act=np.zeros(X.shape,bool)
 dest=np.zeros_like(X);zona=np.full_like(X,'',dtype='<U3')
 hu=act.copy();ds=np.full_like(X,99.)
 for k in keys:
  res=pintar(k,X,Z,old,step)
  if not res:continue
  xy,val,new,dst,wet=res
  peso=np.linalg.norm(new-old[xy],axis=-1)
  add=val & (peso>dest[xy]+.05)
  goal[xy]=np.where(add[:,None],new,goal[xy])
  act[xy]|=val;dest[xy]=np.maximum(peso,dest[xy])
  zona[xy]=np.where(add,k,zona[xy])
  hu[xy]|=wet;ds[xy]=np.minimum(ds[xy],dst)
 touched=set()
 raw=bytearray(b)
 for a,c in np.unique(np.argwhere(dest>4.)//4,axis=0):
  s=np.s_[a*4:a*4+4,c*4:c*4+4]
  adr=(a*w//4+c)*16
  z0=b[adr:adr+16]
  out=mult(z0,old[s],goal[s],act[s]&(zona[s]!=''))
  if z0!=out:
   raw[adr:adr+16]=out;touched.add((a,c))
 g=bytes(raw);post=np.asarray(dds(g,w,w,0xff05));diff=(post!=pre).any(axis=-1)
 assert np.array_equal(pre[:,:,3],post[:,:,3])and np.all(act[diff])
 assert np.all(zona[diff&hu]=='MG')
 assert np.all(post[diff&hu,:3].sum(1)<=1)
 assert np.all(post[diff,:3].sum(1)<=260)
 marks=[]
 for r,c in np.argwhere(diff):
  k=str(zona[r,c]);a,bp=float(X[r,c]),float(Z[r,c]);rv=material(a,bp)
  assert '_l00_l01_l02_' in rv or k=='VR',rv
  marks.append(dict(x=a,z=bp,s=k,m=lev,antes=pre[r,c,:3].astype(int).tolist(),actual=post[r,c,:3].astype(int).tolist(),distancia=round(float(ds[r,c]),3)))
 return g,marks,len(touched)
def localizable(k):
 x,z,a,b=centros[k]
 m=material(x,z)
 p=data(m)
 return [m,code(p)]
def fabricar(root=work):
 autover();registrados={};cambios={}
 output={}
 for (i,j),focos in afectadas().items():
  name=capa(i,j);src=data(name)
  kind,off,h,lst=extraer(src);assert kind==0xff05
  nuevo={};ins=[]
  for l in range(2):
   w,c,o,b=lst[l];r,f,n=nivel(i,j,focos,l,w,b)
   nuevo[l]=r
   for obj in f:
    q=(l,obj['x'],obj['z'])
    assert registrados.setdefault(q,obj)==obj,(i,j,q)
   ins.append(dict(resolucion_m=1<<l,bloques=n,muestras=len(f)))
  q=reunir(src,nuevo)
  output[i,j]=q
  if q!=src:
   put(root/'proyecto'/name,q)
   cambios[name]=dict(original=code(src),resultado=code(q),puntos=focos,mips=ins)
   print(i,j,focos,[o['muestras']for o in ins],flush=True)
 for (i,j),buf in output.items():
  kind,off,h,lst=extraer(buf)
  for l in range(2):
   w,c,o,b=lst[l];real=np.asarray(dds(b,w,w,kind))
   if not l:assert np.array_equal(real,textura(buf))
   for (v,x,z),d in registrados.items():
    if v!=l:continue
    ix,iz=int((x-384*i+64)//(1<<l)),int((12288-z-384*j+64)//(1<<l))
    if 0<=ix<w and 0<=iz<w:assert real[iz,ix,:3].tolist()==d['actual'],(i,j,l,x,z,d)
 detalle=[]
 for k,(x,z,a,b)in centros.items():
  pts=[v for q,v in registrados.items()if q[0]==0 and v['s']==k]
  div=[v for v in pts if np.hypot((v['x']-x)/a,(v['z']-z)/b)<.51]
  row=[round(float(np.mean([1.-sum(v[t])/255. for v in div])),3) if div else None for t in ('antes','actual')]
  info=dict(id=k,texeles=len(pts),centro=len(div),grava_foco_cambiado=row,capa=localizable(k))
  print(k,len(pts),len(div),row,flush=True)
  detalle.append(info)
 save(root/'terreno.json',dict(entrada=A['mapa'],capas=cambios,detalle=detalle,muestras=list(registrados.values())))
 return cambios
if __name__=='__main__':fabricar(work/'v2')
