from emplazamientos import *
from tejido import contener,decode,colorear
class Ojos:
 def __init__(self):
  self.t=terreno_final();self.vig=vigente()['agua']
  self.cruces=read(D/'ramales.json')['cruces'];self.red=caminos()
  self.water=np.load(C/'litoral.npz')['y']
  self.pick=[];self.info=[]
  self.rng=np.random.default_rng(116182)
  for n,b in read(D/'paso2/obra.json')['objetos'].items():self.cruces[b['paso']]=b
  for n,b in read(D/'embarque2/obra.json')['objetos'].items():self.cruces[b['nombre']]=b
  p=xz.copy()
  with np.load(C/'vegetacion.npz')as n:
   ix=n['planta'][n['traslado']];d=n['nuevo'][n['traslado']].astype(float)-n['antes'][n['traslado']].astype(float);p[ix]+=d[:,::2]
  self.veg=cKDTree(p)
  self.radio=catarr('radioV')[mi]*np.linalg.norm(ob['matrix'][sel,:3],axis=1)
  self.radio=np.where(tipos=='tronco',.13,np.where(tipos=='carrizo',.26,np.clip(self.radio,.18,2.1)))
  self.col=np.where(tipos=='tronco',1.8,np.clip(catarr('radio')[mi],.23,1.45))
  self.borde=ndi.distance_transform_edt(~(self.t<=self.water))*6
 def foto(self,nombre,subt,tipo,ref,extra=None):
  idd='V%02d'%(len(self.pick)+1)
  if tipo=='ribera':
   # Elegir tangencia hacia el agua en un tramo que haya recibido cambios de terreno.
   x,z=ref;iy,ix=celda(np.float64(x),np.float64(z));cerca=extra or 170
   t=np.where((self.t>self.water)&(self.borde<=8.6)&(abs(self.t-h)>.002)&(self.t<self.water+1.6))
   p0=np.c_[t[1]*6,N-t[0]*6]
   loc=leng(p0-ref)
   centro=p0[loc<cerca]
   if len(centro)<5:
    t=np.where((self.t>self.water)&(self.borde<=8.6)&(self.t<self.water+1.6));p0=np.c_[t[1]*6,N-t[0]*6]
    centro=p0[leng(p0-ref)<cerca]
   assert len(centro),idd
   goal=centro[self.rng.integers(len(centro),size=2000)].astype(float)
   r=self.rng.uniform(0,math.tau,len(goal));v=np.c_[np.sin(r),np.cos(r)]
   look=goal+v*3.1;feet=goal-v*self.rng.uniform(6,13,len(v))[:,None]
   y=suelo(look,self.water);ground=suelo(look,self.t)
   # Línea de agua al fondo. Un lado abre al bosque y el otro queda sobre el mar.
   f=goal[:,None,:]+np.linspace(-2.,13.,5)[None,:,None]*v[:,None,:]
   pro=f[:,None,:,:]+np.asarray([-6.,6.])[None,:,None,None]*perp(v)[:,None,None,:]
   a=pro.reshape(-1,2)
   sec=(suelo(a,self.t)>suelo(a,self.water)).reshape(-1,2,5).sum(2)
   ok=np.abs(sec[:,0]-sec[:,1])
   coste=1.65*(5-ok)+leng(goal-ref)*.039+abs(y-ground)*2.1+.28*abs(leng(feet-goal)-8.8)
   cap=np.maximum(y,ground)+.08
   extra_ok=(self.borde[celda(*feet.T)]<19)&(suelo(feet,self.t)>suelo(feet,self.water)+.21)
  elif tipo in ('senda','sendero','arcén'):
   s=equi(self.red[ref]if tipo!='arcén'else np.asarray(viario[ref]['p']),.7)
   dist=round(11/.7);f=np.arange(len(s));f=f[f+dist<len(s)]
   if len(f)>950:f=f[::2]
   idx=np.r_[f,f+dist];jdx=np.r_[f+dist,f];feet=s[idx];look=s[jdx]
   dr=unit(look-feet)
   if tipo=='arcén':
    lado=perp(dr)*(5.6 if viario[ref]['cat']==1 else 4.8)
    feet=feet+lado;look=look+lado*.42
   cap=suelo(look,self.t)+(.40 if tipo=='sendero'else .09)
   coste=leng(feet-extra)*.031 if extra is not None else np.zeros(len(feet))
   if tipo!='arcén':
    coste+=np.abs(leng(look-feet)-11.)*.9
   extra_ok=leng(look-feet)>7.
  elif tipo=='pinar':
   r=self.rng.uniform(0,math.tau,1824)
   feet=np.asarray(ref)+self.rng.normal(0.,19.,(len(r),2));look=feet+np.c_[np.sin(r),np.cos(r)]*13.
   cap=suelo(look,self.t)+.93;coste=leng(feet-ref)*.044
   extra_ok=np.ones(len(r),bool)
  else:
   dat=self.cruces[ref]
   if tipo=='vía':
    obj=np.asarray(dat['centro']);u=np.asarray(dat['normal']);yt=dat['cota'];ancho=1.4;R=7.8
   else:
    ras=np.asarray(dat['rasante']);pts=ras.mean(1);m=len(pts)//2
    obj=pts[m,::2];u=unit(pts[-1,::2]-pts[0,::2]);ancho=1.45
    yt=pts[m,1];R=6.+leng(pts[0,::2]-pts[-1,::2])*.5
   s=self.rng.choice([-1.,1.],size=1200)
   if tipo=='andén':s[:]=1.
   r=self.rng.uniform(R-1.6,R+2.6,len(s))
   lat=self.rng.normal(.93 if tipo=='pasarela'else 0.,1.42,len(s))
   feet=obj+s[:,None]*r[:,None]*u+lat[:,None]*perp(u);look=feet*0.+obj
   cap=np.full(len(s),yt+(.12 if tipo=='vía'else .34))
   coste=abs(abs(lat)-(2.85 if tipo=='pasarela' else 1.15))*.7+abs(r-R)*.40
   extra_ok=np.ones(len(s),bool)
  a=grid(*feet.T);yy=suelo(feet,self.t)
  valido=extra_ok&~self.vig[a]&~mascara2()['vial'][a]&~vigente()['orillas'][a]&(yy>1.02)&(yy>suelo(feet,self.water)+.085)
  if tipo!='andén':valido&=~mascara2()['tren'][a]
  else:valido&=tablero()['tren'].query(feet)[0]>2.5
  g=celda(*feet.T)
  valido&=~campo['apoyos'][g] if tipo in ('ribera','senda','pinar','sendero','arcén') else True
  # Posición y línea de visión, sin colocar al jugador sobre un tablero ni en una mata.
  radio,ag=self.veg.query(feet,k=5)
  libre=(radio-self.col[ag]).min(1)
  valido&=libre>.63
  r=feet[:,None,:]+(look-feet)[:,None,:]*np.linspace(0.,.94,15)[None,:,None]
  d,j=self.veg.query(r.reshape(-1,2),k=5)
  dif=(d-self.radio[j]).min(1).reshape(len(feet),-1)
  despeje=dif[:,:6].min(1)
  coste+=3*np.maximum(0.,1.10-despeje)+np.maximum(.56-dif,0.).sum(1)*1.3
  altura=yy[:,None]+1.62+(cap[:,None]-yy[:,None]-1.62)*np.linspace(0.,.94,15)
  tapa=(suelo(r.reshape(-1,2),self.t).reshape(altura.shape)>altura-.01)
  coste+=tapa.sum(1)*2.7
  subida=np.degrees(np.arctan2(cap-yy-1.62,leng(look-feet)))
  coste+=np.maximum(0.,np.abs(subida+9.)-6.)*.56
  valido&=(subida>-27.)&(subida<8.)
  if not np.any(valido):raise ValueError((idd,nombre,'sin pies secos',len(feet)))
  ix=np.flatnonzero(valido);k=ix[np.argmin(coste[ix])]
  def vector(p,y):return np.array([p[0],y,p[1]]).round(6)
  origen=vector(feet[k],yy[k]);objetivo=vector(look[k],cap[k])
  alts=[]
  for d0 in [.45,.83,1.25,1.90]:
   for w in ([1,0],[0,1],[0,-1],[-1,0],[.71,.71],[-.71,.71]):
    qq=feet[k]+np.asarray(w)*d0;g=grid(*qq)
    if self.vig[g]or mascara2()['vial'][g]or vigente()['orillas'][g]:continue
    if tipo!='andén'and mascara2()['tren'][g]:continue
    m0,u=self.veg.query(qq,k=5)
    if min(m0-self.col[u])<.61:continue
    alt=suelo(qq[None],self.t)[0]
    if abs(alt-yy[k])>.24:continue
    alts.append(vector(qq,alt))
    if len(alts)==4:break
   if len(alts)==4:break
  print(idd,nombre,sector(*feet[k])+1,origen.round(1),objetivo.round(1),'coste',round(coste[k],1),'libre',round(despeje[k],1),len(alts),flush=True)
  self.pick.append(dict(id=idd,feet=origen,target=objetivo,alts=alts))
  self.info.append(dict(id=idd,titulo=nombre,subtitulo=subt,sector=sector(*feet[k])+1,tipo=tipo,lugar=ref,frente=despeje[k],coste=coste[k]))
def recorrido(nombre):
 v=Ojos();f=v.foto
 f('Golfo occidental','Encuentro de arena y bosque desde el islote.','ribera',[1326,10615],125)
 f('Sosnovy Bor','Cruce de la pista peatonal con el tren.','vía','E1')
 f('Moskovski','Nuevo acceso de madera al extremo del andén.','andén','Moskovski')
 f('Ládoga','Contorno de la salida del lago hacia el Neva.','ribera',[10875,10345],348)
 f('Ust-Luga','Rampa de la terminal y camino hacia la bahía.','andén','Ust-Luga')
 f('Kingisepp','Curva de incorporación de la pista sur.','senda','N03',[3466,6358])
 f('Gátchina','Continuidad del sendero por las vías.','vía','E2')
 f('Tosno','Remate bajo a la salida de la estación.','vía','E5')
 f('Gdov','Transición de senda costera a bosque.','sendero','S09a')
 f('Saba','Curva de ribera cercana al camino.','ribera',[4797,5385],100)
 f('Mshinskoye','Interior del pinar con mayor carga geométrica estimada.','pinar',[8512,5568])
 f('Tigoda','Sotobosque a ambos lados de la senda oriental.','sendero','S12c',[10113,5222])
 f('Peipus','Salida del pinar y orilla del lago.','ribera',[1260,2080],247)
 f('Paso oeste','Encuentro de la pasarela larga con el talud.','pasarela','S13d')
 f('Pliussa','Tablero y apoyos de la pasarela corta.','pasarela','S14b')
 f('Luga','Desvío de tierra junto a la línea del sur.','senda','N09')
 f('Ilmen','Orilla baja y vegetación lacustre.','ribera',[11358,1597],188)
 f('Narva','Bajada de la estación por el lado occidental.','andén','Narva')
 f('Bosque central','Claro y linde en la salida de la reserva.','sendero','S11c',[8244,6078])
 f('Pista de enlace','Transición del firme al arcén en carretera secundaria.','arcén',next(i for i,s in enumerate(viario)if s['cat']==1 and cum(np.asarray(s['p']))[-1]>520))
 save(D/(nombre+'.json'),v.pick);save(D/(nombre+'-sitios.json'),v.info)
if __name__=='__main__':recorrido(sys.argv[1])
