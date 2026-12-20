"""Material TerrainX de Baltic. Actualiza los canales de uso y la ortofoto de cada baldosa afectada."""
from replantar import *
from anclas import MUESTRA
import ctypes as ct,ast
sys.path.insert(0,str(TMP/'micros'))
import lzokay
from road_texture_inputs.consume import dds
def herramientas():
 p=SE/'fuentes/textura.py'
 assert sha(p)=='7f9d6989d0111484231edb44ea7a1f375aab471caefe55d573e43aa4faec9ce4'
 assert sha(TMP/'tex.dll')=='7f1a1c7d9f32078acfc84f4852f09ad7068fd95000606f6674ab142bc3301ed3'
 f=[t for t in ast.parse(p.read_text(encoding='utf8')).body if isinstance(t,ast.FunctionDef)and t.name in ('herramientas','motor','empaquetar','ensamblar')]
 sc=dict(np=np,struct=struct,lzokay=lzokay,dds=dds,ct=ct,ast=ast,lru_cache=lru_cache,M=ROOT/'reviews/baltic-margenes-20261217',D=TMP,sha=sha)
 exec(compile(ast.Module(f,[]),str(p),'exec'),sc)
 sc['extraer'],sc['reunir']=sc['herramientas']()
 return sc['extraer'],sc['empaquetar'],sc['ensamblar']
extraer,empaquetar,ensamblar=herramientas()
@lru_cache(1)
def paa():
 a=read(D0/'anclas.json')
 out={}
 for n,huella in a['datos'].items():
  if not n.endswith('.paa'):continue
  kind,x,z,_=Path(n).stem.split('_')
  b=(MUESTRA/n).read_bytes()
  assert code(b)==huella
  out[int(x),int(z),kind]=n[len(WORLD)+1:],b
 return out
def decode(m,t):return np.array(dds(m[-1],m[0],m[0],t))
def ancho(i,j):
 a=i*384-64;b=12288-j*384+64
 return (a,b-512,a+512,b)
def frac(v,a=0.,b=1.):
 x=np.clip((v-a)/(b-a),0.,1.);return x*x*(3.-2*x)
def suave(p,veces=2):
 p=matriz(p)
 for i in range(veces):
  v=p[1:]-p[:-1]
  p=np.vstack([p[0],np.stack([p[:-1]+v*.23,p[1:]-v*.23],axis=1).reshape(-1,2),p[-1]])
 return p
def trazar(p):
 a=sh.LineString(p).simplify(.49)
 return sh.LineString(suave(sh.get_coordinates(a))).simplify(.11)
class Tinta:
 def __init__(self,i,j,M,S):
  self.M=M[:,:,:3].astype(float)/255.;self.S=S[:,:,:3].astype(float)
  self.x0,_,_,self.z1=ancho(i,j)
  x,z=np.meshgrid(self.x0+np.arange(512)+.5,self.z1-np.arange(512)-.5)
  self.x=x;self.z=z
  self.noise=.38*np.cos(x*.628+z*.712)+.24*np.sin(1.81*z-.831*x)+.24*np.cos(x*2.15+1.758*z)+.14*np.sin(1.67*x-z*.366)
  self.macro=.47*np.sin(.136*x+z*.163)+.29*np.cos(.307*z-.134*x)+.24*np.sin(.416*x-.271*z)
  self.w=np.zeros(x.shape,'B')
  self.peso=np.zeros(x.shape);self.uso=np.zeros(x.shape,dtype='i')
  self.zona=sh.box(*ancho(i,j))
  y=coords(alturas(),np.stack([x,z],2));q=(2047-np.rint(z/6.).astype('i'),np.rint(x/6.).astype('i'))
  mm=masks()
  self.cerrar=(y<1.27)|mm['hum'][q]|mm['situacion_reserva'][q]|mm['zonasv_agua'][q]|mm['situacion_apoyos'][q]
 def puntos(self,geom,limite):
  a,b,c,d=geom.bounds
  l,r=max(0,math.floor(a-self.x0-limite)),min(512,math.ceil(c-self.x0+limite))
  t,h=max(0,math.floor(self.z1-d-limite)),min(512,math.ceil(self.z1-b+limite))
  if r<=l or h<=t:return None,None
  idx=np.s_[t:h,l:r]
  return idx,sh.points(self.x[idx],self.z[idx])
 def capa(self,geom,color,canal,radio,taper,ruido=.24,pot=1.,modo=0,par=0.):
  idx,ps=self.puntos(geom,radio+taper+abs(ruido)*2+1.)
  if idx is None:return
  d=sh.distance(geom,ps)
  ond=self.noise[idx];ola=self.macro[idx]
  borde=radio+ruido*(.65*ond+.74*ola)
  peso=pot*(1-frac(d,borde,borde+taper))
  ton=np.array(color,dtype=float)+(3.7*ond+2.7*ola)[:,:,None]*[1.,.96,.79]
  cp=matriz(canal)[None,None,:]
  if modo in (2,3):
   huella=np.exp(-((d-(1.01 if modo==2 else .82))/.37)**2)
   medio=1.-frac(d,.06,.98)
   vivo=.17+.1*ola+.088*ond
   peso*=np.clip(.93+.074*huella-.69*medio*vivo+.06*ond,.0,1.)
   ton+=((huella-.32*medio)*5)[:,:,None]*[1.,.91,.73]
  if modo==5:peso*=np.clip(.86+.14*ola,0.,1.)
  if modo==6:peso*=np.clip(.69+.23*ola+.12*ond,.33,1.)
  hit=(peso>=.046)&~self.cerrar[idx]
  if not hit.any():return
  # Entre senderos vecinos solo prevalece el más pisado. Se conserva el orden para las capas base.
  if par:
   hit&=(peso*par>=self.peso[idx])
   self.peso[idx][hit]=peso[hit]*par
  alfa=np.where(hit,peso,0.)[:,:,None]
  self.S[idx]+=alfa*(ton-self.S[idx])
  self.M[idx]+=alfa*(cp-self.M[idx])
  self.w[idx][hit]=np.maximum(self.w[idx][hit],np.uint8(1+np.rint(8.*peso[hit])))
  self.uso[idx][hit]=modo
 def pintar(self,li,rutas):
  for loc in 'MBUP':
   if not self.zona.intersects(sh.box(*V[loc]).buffer(55.)):continue
   os=[o for o in li if o.loc==loc]
   for o in os:
    if o.uso=='vivienda'and not o.k.startswith('houseblock_'):
     self.capa(o.huella,[63,65,37],[.052,.765,.183],3.2,6.6,1.44,.63,5)
    elif o.uso=='verde'and o.serie.startswith('huerto'):
     self.capa(o.huella,[47,55,26],[.16,.63,.21],1.3,4.,1.23,.71,5)
   for recta,t in patios(loc):
    c=[76,72,61]if t=='grava'else [87,80,64]if t=='plaza'else[84,76,51]
    self.capa(recta.buffer(-1.7),c,[.018,.021,.006],.58,3.8,.85,.77 if t!='grava'else .96,6 if loc=='B'else 1)
   for o in os:
    if o.futuro:
     if o.loc=='B':self.capa(o.huella.buffer(-1.6),[71,68,43],[.075,.56,.05],.3,3.75,1.53,.81,6)
     elif o.loc=='U':self.capa(o.huella.buffer(-1.1),[83,78,57],[.12,.27,.12],.18,3.,.84,.83,6)
     continue
    if o.permanente or o.uso in ('calle','carga'):
     patio=1.8 if o.uso in ('vivienda','taller')else 1.24
     c=[68,65,53]if loc in 'MP'else[75,68,47]
     self.capa(o.huella,c,[.004,.003,.0],.77,patio,.22,1.,1)
    if o.uso in ('barca','detalle') and not o.k.startswith(('lamp_','power_pole')):
     self.capa(o.huella,[79,71,52],[.08,.14,.015],.24,1.58,.27,.78,5)
    if o.uso=='cerca'and o.k.startswith('wall_wood'):
     self.capa(o.huella,[51,58,27],[.22,.47,.30],.34,1.25,.33,.37,5)
   for t in rutas:
    if not t['id'].startswith(loc):continue
    pc=trazar(t['p'])if t['largo']>.15 else sh.Point(t['origen'])
    rad=.48 if t['tipo'] in ('anexo','vivienda')else .76
    self.capa(pc,[83,75,54],[.075,.031,.011],rad,1.12,.23,.87,5,par=.74)
   for r in sorted(calles_loc(loc),key=lambda q:q.ancho):
    rad=r.ancho*.5
    tp=r.firme
    pc=sh.LineString(suave(r.xy))if tp in ('arena','tierra')else r.linea
    if tp in ('arena','tierra'):
     self.capa(pc,[88,79,56],[.029,.026,.004],rad*.64,rad*.66+.32,.37,.87 if tp=='arena'else 1.,3 if tp=='arena'else 2)
    elif tp=='grava':
     self.capa(pc,[88,81,61],[.013,.018,.002],rad-.28,1.7,.35,1.,1)
    else:
     self.capa(pc,[64,63,54],[.002,.000,.000],rad-.03,1.24,.21,1.,4)
   for o in os:
    if o.uso=='vivienda'and o.k.startswith('houseblock_'):
     self.capa(o.huella,[61,56,47],[0.,0.,0.],.75,1.01,.16,1.,1)
  self.M/=np.maximum(1.,self.M.sum(2,keepdims=True))
  # Un bloque DXT dispone de cuatro colores compartidos. Si contiene una solera, resolverlo
  # entero con prioridad baja en el borde y sin dar permiso sobre celdas protegidas.
  dominio=self.w>=7
  bloques=dominio.reshape(128,4,128,4).any((1,3)).repeat(4,0).repeat(4,1)
  self.w[bloques&(self.w==0)&(~self.cerrar)]=1
  assert not np.any(self.w[self.cerrar])
  return np.uint8(np.rint(self.M*255)),np.uint8(np.clip(np.rint(self.S),0,255)),self.w
def hacer(i,j,li,rutas):
 orig={};datos={}
 for t in 'ms':
  n,b=paa()[i,j,t]
  tipo,off,header,mips=extraer(b)
  orig[t]=n,b,tipo,mips
  datos[t]=decode(mips[0],tipo)
  assert datos[t].shape==(512,512,4)
 tinta=Tinta(i,j,datos['m'],datos['s'])
 M,S,w=tinta.pintar(li,rutas)
 if not np.any(w):return {}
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
  if final!=b:
   sal[n]=(final,code(b),int(dif0.any(2).sum()),int(dif0[64:-64,64:-64,:].any(2).sum()))
 return sal
def contrastar(sal):
 # Comparar también las zonas que se repiten en dos y cuatro archivos.
 tab={}
 for (i,j,t),(n,b)in paa().items():
  bb=sal[n][0]if n in sal else b
  d=extraer(bb)[3];d0=extraer(b)[3]
  bs=16 if t=='m'else 8
  for a in range(5):
   w=d[a][0]//4
   tab[i,j,t,a]=(np.frombuffer(d[a][-1],dtype='B').reshape(w,w,bs),np.frombuffer(d0[a][-1],dtype='B').reshape(w,w,bs))
 ok=0
 for (i,j,t,a),(u,u0)in tab.items():
  b=len(u)//4
  for di,dj in [(1,0),(0,1)]:
   if (i+di,j+dj,t,a)not in tab:continue
   v,v0=tab[i+di,j+dj,t,a]
   z0,z1=(np.s_[:,-b:],np.s_[:,:b])if di else(np.s_[-b:,:],np.s_[:b,:])
   diff=np.any(u[z0]!=v[z1],2);prev=np.any(u0[z0]!=v0[z1],2)
   assert not (diff&~prev).any(),(i,j,t,a,di,np.sum(diff&~prev))
   ok+=1
 return ok
def trabajo(fase='revestir'):
 li=traer()
 rutas=read(D0/'transito.json')['exteriores']
 mod={}
 for i,j in sorted(set((i,j)for i,j,t in paa())):
  cambios=hacer(i,j,li,rutas)
  if cambios:print('tesela',i,j,[d[3]for d in cambios.values()],flush=True)
  mod.update(cambios)
 assert len(mod)>0
 print(len(mod),'PAA. Solapes',contrastar(mod))
 p=TALLER/fase
 p.mkdir(exist_ok=True)
 assert not (p/'resultado.json').exists()
 tabla={}
 with zipfile.ZipFile(p/'uso.zip','w',zipfile.ZIP_STORED)as z:
  for n,(b,d0,v,u)in mod.items():
   z.writestr(zipfile.ZipInfo(n,(2026,12,17,0,0,0)),b)
   tabla[n]=dict(nuevo=code(b),antes=d0,bytes=len(b),pix=v,nucleo=u)
 (p/'resultado.json').write_bytes(enc(tabla))
 return tabla
if __name__=='__main__':trabajo(*sys.argv[1:])
